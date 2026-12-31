// 在给定容器里挂载产品生态三维树。Three.js 在 onMounted 之后才动态加载，不进入预渲染与首屏包。
// status：loading → ready；浏览器不支持 WebGL 或加载失败时为 fallback，由页面显示替代内容。
import { onBeforeUnmount, onMounted, ref, shallowRef } from 'vue'
import { ecoLayers } from '../data/ecosystem.js'

export function useEcoScene(stageRef, { lazy = false, ...options } = {}) {
  const status = ref('loading')
  const scene = shallowRef(null)
  let unmounted = false
  let observer

  async function start() {
    try {
      const probe = document.createElement('canvas')
      if (!(probe.getContext('webgl2') || probe.getContext('webgl'))) throw new Error('no webgl')
      const { createEcoScene } = await import('../utils/ecoScene.js')
      if (unmounted || !stageRef.value) return
      scene.value = createEcoScene(stageRef.value, {
        layers: ecoLayers,
        reducedMotion: window.matchMedia('(prefers-reduced-motion: reduce)').matches,
        coarsePointer: window.matchMedia('(pointer: coarse)').matches,
        ...options,
      })
      status.value = 'ready'
    } catch {
      if (!unmounted) status.value = 'fallback'
    }
  }

  onMounted(() => {
    if (!lazy) return start()
    if (!window.IntersectionObserver) {
      status.value = 'fallback'
      return
    }
    // 首页的三维图位于下方，接近视口时再下载 Three.js 并申请 WebGL 上下文。
    observer = new IntersectionObserver(([entry]) => {
      if (!entry.isIntersecting || unmounted) return
      observer.disconnect()
      start()
    }, { rootMargin: '320px 0px' })
    observer.observe(stageRef.value)
  })

  onBeforeUnmount(() => {
    unmounted = true
    observer?.disconnect()
    scene.value?.dispose()
  })

  return { status, scene }
}
