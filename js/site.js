/* ==========================================================================
   Tello Drone Lab - small site script
   Two jobs, kept simple and commented:
     1. Add a "Copy" button to every code block.
     2. Highlight the current section in the left-hand section nav.
   ========================================================================== */

/* ----- 1. Copy buttons on code blocks ----------------------------------------
   Every code sample on the site lives in a <div class="codeblock"> wrapper.
   We add one button per block; clicking it copies the code text (not the
   filename bar) to the clipboard. */
document.addEventListener('DOMContentLoaded', function () {
  document.querySelectorAll('.codeblock').forEach(function (block) {
    var btn = document.createElement('button');
    btn.className = 'copy-btn';
    btn.type = 'button';
    btn.textContent = 'Copy';
    btn.addEventListener('click', function () {
      var code = block.querySelector('pre code');
      var text = code ? code.innerText : '';
      // navigator.clipboard needs HTTPS (the site is HTTPS), with a fallback
      // for older browsers using a temporary textarea.
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(function () { markCopied(btn); });
      } else {
        var ta = document.createElement('textarea');
        ta.value = text;
        document.body.appendChild(ta);
        ta.select();
        document.execCommand('copy');
        document.body.removeChild(ta);
        markCopied(btn);
      }
    });
    block.appendChild(btn);
  });

  function markCopied(btn) {
    btn.textContent = 'Copied';
    btn.classList.add('copied');
    setTimeout(function () {
      btn.textContent = 'Copy';
      btn.classList.remove('copied');
    }, 1600);
  }

  /* ----- 2. Scroll-spy for the section nav ----------------------------------
     As the reader scrolls, mark the matching nav link with .current. */
  var navLinks = document.querySelectorAll('.section-nav a[href^="#"]');
  if (navLinks.length > 0) {
    var sections = [];
    navLinks.forEach(function (link) {
      var target = document.querySelector(link.getAttribute('href'));
      if (target) sections.push({ link: link, target: target });
    });

    function onScroll() {
      var current = null;
      sections.forEach(function (item) {
        // A section counts as "current" once its top passes 120px from the top.
        if (item.target.getBoundingClientRect().top <= 120) current = item;
      });
      sections.forEach(function (item) { item.link.classList.remove('current'); });
      if (current) current.link.classList.add('current');
    }

    document.addEventListener('scroll', onScroll, { passive: true });
    onScroll(); // run once on load so the first section is highlighted
  }
});
