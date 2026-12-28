import DefaultTheme from 'vitepress/theme'
import { h } from 'vue'
import VersionHighlight from './VersionHighlight.vue'
import './custom.css'

export default {
  extends: DefaultTheme,
  Layout() {
    return h(DefaultTheme.Layout, null, {
      'home-hero-info-after': () => h(VersionHighlight)
    })
  }
}
