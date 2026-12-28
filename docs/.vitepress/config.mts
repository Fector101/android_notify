import { defineConfig } from 'vitepress'

export default defineConfig({
  title: 'Android-Notify',
  description: 'Pythonic Android notifications for Kivy and Flet apps',
  cleanUrls: true,
  lastUpdated: false,
  srcExclude: ['README.md'],
  themeConfig: {
    editLink: {
      pattern: 'https://github.com/Fector101/android_notify/edit/main/docs/:path',
      text: 'Edit this page on GitHub'
    },
    nav: [
      { text: 'Guide', link: '/getting-started/installation' },
      { text: 'Reference', link: '/reference/api' },
      { text: 'Changelog', link: '/reference/changelog' },
      { text: 'GitHub', link: 'https://github.com/Fector101/android_notify' }
    ],
    sidebar: [
      {
        text: 'Getting Started',
        items: [
          { text: 'Installation', link: '/getting-started/installation' },
          { text: 'Quick Start', link: '/getting-started/quickstart' }
        ]
      },
      {
        text: 'Guides',
        items: [
          { text: 'Notifications', link: '/guides/notifications' },
          { text: 'Advanced', link: '/guides/advanced' },
          { text: 'Foreground Services', link: '/guides/foreground-services' },
          { text: 'Media Notifications', link: '/guides/media-notifications' }
        ]
      },
      {
        text: 'Reference',
        items: [
          { text: 'Overview', link: '/reference/api' },
          { text: 'Notification', link: '/reference/notification' },
          { text: 'NotificationHandler', link: '/reference/notification-handler' },
          { text: 'Media API', link: '/reference/media' },
          { text: 'Utilities', link: '/reference/utilities' },
          { text: 'Changelog', link: '/reference/changelog' }
        ]
      },
      {
        text: 'Support',
        items: [
          { text: 'Troubleshooting', link: '/support/troubleshooting' }
        ]
      }
    ],
    socialLinks: [
      { icon: 'github', link: 'https://github.com/Fector101/android_notify' }
    ],
    search: { provider: 'local' },
    outline: { level: [2, 3], label: 'On this page' },
    docFooter: { prev: 'Previous', next: 'Next' }
  }
})
