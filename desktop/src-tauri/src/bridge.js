// Runs before the page's own scripts on every page the window loads. The terminal
// looks for this object to know it is inside the desktop shell.
;(function () {
  Object.defineProperty(window, '__BOOKSMART_DESKTOP__', {
    value: Object.freeze({
      version: 1,
      notify: function (message) {
        window.__TAURI_INTERNALS__.invoke('notify', { message: message }).catch(function (error) {
          console.warn('BookSmart desktop: the notification was refused.', error)
        })
      },
      get_sound: function () {
        return window.__TAURI_INTERNALS__.invoke('get_sound', {})
      },
      set_sound: function (sound) {
        return window.__TAURI_INTERNALS__.invoke('set_sound', { sound: sound })
      },
      test_sound: function () {
        return window.__TAURI_INTERNALS__.invoke('test_sound', {})
      },
      stop_sound: function () {
        return window.__TAURI_INTERNALS__.invoke('stop_sound', {})
      }
    })
  })
})()
