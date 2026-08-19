(function () {
  var reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  var navbar = document.getElementById('navbar');
  if (navbar) {
    var onScroll = function () {
      navbar.classList.toggle('scrolled', window.scrollY > 8);
    };
    onScroll();
    window.addEventListener('scroll', onScroll, { passive: true });
  }

  var revealEls = document.querySelectorAll('.reveal');
  if (revealEls.length) {
    if (reduceMotion || !('IntersectionObserver' in window)) {
      revealEls.forEach(function (el) { el.classList.add('visible'); });
    } else {
      var observer = new IntersectionObserver(
        function (entries) {
          entries.forEach(function (entry) {
            if (entry.isIntersecting) {
              entry.target.classList.add('visible');
              observer.unobserve(entry.target);
            }
          });
        },
        { threshold: 0.12, rootMargin: '0px 0px -40px 0px' }
      );
      revealEls.forEach(function (el) { observer.observe(el); });
    }
  }

  function copyText(text) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      return navigator.clipboard.writeText(text);
    }
    return new Promise(function (resolve, reject) {
      try {
        var ta = document.createElement('textarea');
        ta.value = text;
        ta.style.position = 'fixed';
        ta.style.opacity = '0';
        document.body.appendChild(ta);
        ta.focus();
        ta.select();
        var ok = document.execCommand('copy');
        document.body.removeChild(ta);
        ok ? resolve() : reject(new Error('execCommand copy failed'));
      } catch (err) {
        reject(err);
      }
    });
  }

  document.querySelectorAll('[data-copy]').forEach(function (btn) {
    var feedback = btn.querySelector('.cb-copied');
    var status = document.getElementById('copyStatus');
    var resetTimer = null;

    btn.addEventListener('click', function () {
      var value = btn.getAttribute('data-copy');
      copyText(value)
        .then(function () {
          if (feedback) feedback.textContent = '[copied]';
          if (status) status.textContent = 'Email address copied to clipboard';
        })
        .catch(function () {
          if (feedback) feedback.textContent = '[copy failed]';
          if (status) status.textContent = 'Could not copy email address';
        })
        .finally(function () {
          if (resetTimer) clearTimeout(resetTimer);
          resetTimer = setTimeout(function () {
            if (feedback) feedback.textContent = '';
          }, 1600);
        });
    });
  });
})();
