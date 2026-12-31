import { describe, it, expect, vi } from 'vitest'
import { mount, flushPromises } from '@vue/test-utils'
import { createRouter, createMemoryHistory } from 'vue-router'
import { createHead } from '@unhead/vue/client'
import { createPinia, setActivePinia } from 'pinia'
import { useCatalogStore } from '../src/stores/catalog.js'
import { useSiteStore } from '../src/stores/site.js'
import HomePage from '../src/pages/HomePage.vue'
import SiteHeader from '../src/components/SiteHeader.vue'
import SiteFooter from '../src/components/SiteFooter.vue'
import { routes } from '../src/router/routes.js'

async function mountAt(component, path, setup) {
  const router = createRouter({ history: createMemoryHistory(), routes })
  const pinia = createPinia()
  setActivePinia(pinia)
  if (setup) setup()
  router.push(path)
  await router.isReady()
  const wrapper = mount(component, { global: { plugins: [router, createHead(), pinia] } })
  await flushPromises()
  return wrapper
}

describe('HomePage', () => {
  const solution = {
    name: '物联网开发平台', slug: 'iot', categoryName: '开发平台', mainImage: '/images/jiejuesix.jpg',
    minPrice: '39800.00', priceUnit: '年', multipleVersions: true,
  }

  it('保留主要入口、生态图和可展开的合作伙伴名单', async () => {
    const home = await mountAt(HomePage, '/')
    expect(home.findAll('h1')).toHaveLength(1)
    const links = home.findAll('a').map((a) => a.attributes('href'))
    expect(links).toEqual(expect.arrayContaining(['/solutions', '/price', '/products', '/products/ecosystem', '/about']))
    expect(home.get('details').text()).toContain('清华大学')
    expect(home.find('details[open]').exists()).toBe(false)
  })

  it('价格和数量来自目录，购买提示跟随开关，咨询电话跟随后台配置', async () => {
    const home = await mountAt(HomePage, '/', () => {
      useCatalogStore().solutions = [solution]
      useSiteStore().servicePhone = '010 1234 5678'
    })
    expect(home.text()).toContain('共 1 套方案')
    expect(home.text()).toContain('¥39,800.00')
    expect(home.get('a[href="/solutions/iot#buy"]').text()).toContain('咨询购买')
    expect(home.get('a[href="tel:01012345678"]').text()).toContain('010 1234 5678')
    expect(home.text()).not.toContain('微信扫码支付')
    useSiteStore().shopEnabled = true
    await flushPromises()
    expect(home.get('a[href="/solutions/iot#buy"]').text()).toContain('立即购买')
    expect(home.text()).toContain('微信扫码支付')
  })

  it('区分加载中、无方案和请求失败，出错可重试，已有的方案继续显示', async () => {
    const home = await mountAt(HomePage, '/')
    const catalog = useCatalogStore()
    expect(home.get('[role="status"]').text()).toContain('正在加载')
    catalog.loadedAt.list = Date.now()
    await flushPromises()
    expect(home.get('[role="status"]').text()).toContain('暂无上架')
    catalog.error = '请求失败'
    await flushPromises()
    const retry = vi.spyOn(catalog, 'loadList').mockResolvedValue()
    await home.get('button').trigger('click')
    expect(retry).toHaveBeenCalledWith({ force: true })
    catalog.solutions = [solution]
    await flushPromises()
    expect(home.find('[role="status"]').exists()).toBe(false)
    expect(home.get('h3').text()).toBe(solution.name)
  })
})

describe('SiteHeader', () => {
  it('解决方案详情页时，一级菜单"解决方案"高亮', async () => {
    const w = await mountAt(SiteHeader, '/solutions/iot')
    const active = w.findAll('.pc-link.active')
    expect(active).toHaveLength(1)
    expect(active[0].text()).toBe('解决方案')
  })

  it('一级菜单都有可点击的链接（触屏可用）', async () => {
    const w = await mountAt(SiteHeader, '/')
    w.findAll('.pc-link').forEach((a) => expect(a.attributes('href')).toBeTruthy())
  })

  it('解决方案下拉菜单由接口数据生成', async () => {
    const w = await mountAt(SiteHeader, '/', () => {
      useCatalogStore().solutions = [{ slug: 'iot', name: '物联网开发平台' }]
    })
    const links = w.findAll('.dropdown a').map((a) => a.attributes('href'))
    expect(links).toContain('/solutions/iot')
    expect(links).toContain('/solutions')
  })

  it('在线购买开放且未登录时显示登录入口', async () => {
    const w = await mountAt(SiteHeader, '/', () => { useSiteStore().shopEnabled = true })
    expect(w.find('.user-link').text()).toBe('登录 / 注册')
    expect(w.find('.user-link').attributes('href')).toBe('/user/login')
  })

  it('移动端菜单可以打开和关闭', async () => {
    const w = await mountAt(SiteHeader, '/')
    expect(w.find('.mobile-menu').classes()).not.toContain('open')
    await w.find('.menu-btn').trigger('click')
    expect(w.find('.mobile-menu').classes()).toContain('open')
    await w.find('.close-btn').trigger('click')
    expect(w.find('.mobile-menu').classes()).not.toContain('open')
    await w.get('.menu-btn').trigger('click')
    await w.get('.mobile-menu a[href="/"]').trigger('click')
    expect(w.get('.menu-btn').attributes('aria-expanded')).toBe('false')
    await w.get('.menu-btn').trigger('click')
    await w.get('.close-btn').trigger('keydown', { key: 'Escape' })
    expect(w.get('.menu-btn').attributes('aria-expanded')).toBe('false')
  })
})

describe('SiteFooter', () => {
  it('展示 ICP 备案号并外链工信部', async () => {
    const w = await mountAt(SiteFooter, '/')
    const icp = w.find('a.icp')
    expect(icp.text()).toContain('京ICP备 15030540号-16')
    expect(icp.attributes('href')).toMatch(/^https:\/\/beian\.miit\.gov\.cn\//)
    expect(icp.attributes('target')).toBe('_blank')
  })

  it('页脚有价格公示、购买协议、隐私政策入口', async () => {
    const w = await mountAt(SiteFooter, '/')
    const hrefs = w.findAll('.legal a').map((a) => a.attributes('href'))
    expect(hrefs).toEqual(expect.arrayContaining(['/price', '/agreement/purchase', '/agreement/privacy']))
  })

  it('网站地图包含常见问题（原站多数页面缺失）', async () => {
    const w = await mountAt(SiteFooter, '/')
    expect(w.find('.sitemap').text()).toContain('常见问题')
  })
})

describe('SiteHeader 实色底', () => {
  it('没有 banner 的页面（支付、用户中心、协议）导航为实色底', async () => {
    for (const p of ['/pay/1', '/user/login', '/agreement/purchase', '/order/confirm']) {
      const w = await mountAt(SiteHeader, p)
      expect(w.find('.site-header').classes(), p).toContain('is-solid')
    }
    const home = await mountAt(SiteHeader, '/')
    expect(home.find('.site-header').classes()).not.toContain('is-solid')
  })
})
