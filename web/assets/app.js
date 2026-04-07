/**
 * Tab navigation: uses View Transitions API when available for smoother page changes.
 */
(function () {
  var nav = document.querySelector("nav.tables");
  if (!nav) return;

  nav.addEventListener("click", function (e) {
    var a = e.target.closest("a[href]");
    if (!a || !nav.contains(a)) return;
    if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button !== 0) return;

    var url = a.href;
    try {
      if (url === window.location.href.split("#")[0]) {
        e.preventDefault();
        return;
      }
    } catch (err) {
      return;
    }

    if (typeof document.startViewTransition === "function") {
      e.preventDefault();
      document.startViewTransition(function () {
        window.location.href = url;
      });
    }
  });
})();
