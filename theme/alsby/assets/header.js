/* Front page: header switcher (classic / video), video pause control and
   transparent header over the video. The initial mode is set inline in <head>. */
(function () {
	var root = document.documentElement;
	var KEY = 'alsby-header';
	var header = document.querySelector('.site-header');
	var video = document.querySelector('.fp-hero-video__media');
	var toggle = document.querySelector('.fp-hero-video__toggle');
	var sw = document.querySelector('.header-switch');
	var reduce = window.matchMedia('(prefers-reduced-motion: reduce)');

	function mode() { return root.getAttribute('data-header') === 'classic' ? 'classic' : 'video'; }

	function setHeaderHeight() {
		if (header) root.style.setProperty('--site-header-h', header.offsetHeight + 'px');
	}

	function updateOverlay() {
		if (!header) return;
		var over = mode() === 'video' && window.scrollY < 40;
		header.classList.toggle('is-over-video', over);
	}

	function setPlaying(play) {
		if (!video) return;
		if (play) { var p = video.play(); if (p && p.catch) p.catch(function () {}); } else { video.pause(); }
		if (toggle) {
			toggle.setAttribute('aria-label', play ? 'Sæt baggrundsvideoen på pause' : 'Afspil baggrundsvideoen');
			toggle.innerHTML = '<i class="ph-bold ' + (play ? 'ph-pause' : 'ph-play') + '" aria-hidden="true"></i>';
		}
	}

	function applyMode() {
		var m = mode();
		if (sw) {
			sw.querySelector('.header-switch__label').textContent = m === 'video' ? 'Video' : 'Klassisk';
			sw.setAttribute('aria-label', 'Skift header – nu: ' + (m === 'video' ? 'video' : 'klassisk'));
		}
		if (video) setPlaying(m === 'video' && !reduce.matches && !video.dataset.userPaused);
		updateOverlay();
	}

	if (sw) {
		sw.addEventListener('click', function () {
			var next = mode() === 'video' ? 'classic' : 'video';
			root.setAttribute('data-header', next);
			try { localStorage.setItem(KEY, next); } catch (e) {}
			applyMode();
		});
	}

	if (toggle && video) {
		toggle.addEventListener('click', function () {
			if (video.paused) { delete video.dataset.userPaused; setPlaying(true); }
			else { video.dataset.userPaused = '1'; setPlaying(false); }
		});
	}

	window.addEventListener('scroll', updateOverlay, { passive: true });
	window.addEventListener('resize', setHeaderHeight);
	setHeaderHeight();
	applyMode();
})();
