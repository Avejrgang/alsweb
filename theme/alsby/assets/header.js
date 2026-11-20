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

	// Firefox can show a black/garbled frame when the native loop wraps around at the very
	// end of the file. Loop ourselves a moment before the end instead.
	if (video) {
		video.loop = false;
		var wrap = function () {
			if (video.duration && video.currentTime >= video.duration - 0.25) video.currentTime = 0;
		};
		video.addEventListener('timeupdate', wrap);
		video.addEventListener('ended', function () { video.currentTime = 0; setPlaying(true); });
	}

	window.addEventListener('scroll', updateOverlay, { passive: true });
	window.addEventListener('resize', setHeaderHeight);
	setHeaderHeight();
	applyMode();
})();
