// AM Swimwear - BERLOOK-style simple interactions

document.addEventListener('DOMContentLoaded', function() {
    var backToTop = document.getElementById('backToTop');
    var hamburger = document.getElementById('hamburger');
    var mobileNav = document.getElementById('mobileNav');
    var headerNav = document.getElementById('headerNav');

    // Back to top
    window.addEventListener('scroll', function() {
        if (backToTop) backToTop.classList.toggle('visible', window.scrollY > 400);
    });
    if (backToTop) {
        backToTop.addEventListener('click', function() {
            window.scrollTo({ top: 0, behavior: 'smooth' });
        });
    }

    // Mobile nav
    if (hamburger && mobileNav) {
        hamburger.addEventListener('click', function() {
            mobileNav.classList.toggle('open');
            hamburger.textContent = mobileNav.classList.contains('open') ? '\u2715' : '\u2630';
        });

        mobileNav.querySelectorAll('a').forEach(function(link) {
            link.addEventListener('click', function() {
                mobileNav.classList.remove('open');
                hamburger.textContent = '\u2630';
            });
        });
    }

    // Active nav link
    if (headerNav) {
        var sections = document.querySelectorAll('section[id]');
        var navLinks = headerNav.querySelectorAll('a');
        window.addEventListener('scroll', function() {
            var scrollY = window.scrollY + 120;
            var current = '';
            sections.forEach(function(section) {
                if (scrollY >= section.offsetTop) {
                    current = section.getAttribute('id');
                }
            });
            navLinks.forEach(function(a) {
                a.classList.toggle('active', a.getAttribute('href') === '#' + current);
            });
        });
    }
});
