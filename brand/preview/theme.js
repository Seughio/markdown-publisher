// The proof starts in the system theme. Carry a manual choice into the guides.
const preference = window.matchMedia('(prefers-color-scheme: dark)')
const systemTone = () => preference.matches ? 'dark' : 'light'
const tone = new URLSearchParams(location.search).get('tone')
function show(tone, manual = false) {
  document.documentElement.dataset.tone = tone
  for (const mode of ['light', 'dark']) {
    document.getElementById(mode).media = mode === tone ? 'all' : 'not all'
  }
  if (manual) {
    for (const link of document.querySelectorAll('article a[href*=".html"]')) {
      const target = new URL(link.href)
      if (target.origin !== location.origin) continue
      target.searchParams.set('tone', tone)
      link.href = target.href
    }
  }
}
const preset = ['light', 'dark'].includes(tone)
show(preset ? tone : systemTone(), preset)
document.querySelector('button').addEventListener('click', () => {
  show(document.documentElement.dataset.tone === 'light' ? 'dark' : 'light', true)
})
preference.addEventListener('change', () => show(systemTone(), true))
