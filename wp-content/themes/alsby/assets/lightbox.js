/* Lightbox for core gallery blocks: click an image to view it large on a dark
   backdrop, move with arrow buttons / arrow keys / swipe, close with Esc or ✕. */
(function () {
	var galleries = document.querySelectorAll('.wp-block-gallery');
	if (!galleries.length || typeof HTMLDialogElement === 'undefined') return;

	// Largest candidate from srcset, falling back to src.
	function fullSrc(img) {
		var best = img.currentSrc || img.src, bestW = 0;
		(img.getAttribute('srcset') || '').split(',').forEach(function (part) {
			var bits = part.trim().split(/\s+/), w = parseInt(bits[1], 10);
			if (bits[0] && w > bestW) { bestW = w; best = bits[0]; }
		});
		return best;
	}

	var dialog = document.createElement('dialog');
	dialog.className = 'lightbox';
	dialog.setAttribute('aria-label', 'Billedfremviser');
	dialog.innerHTML =
		'<figure class="lightbox__figure"><img class="lightbox__img" alt=""><figcaption class="lightbox__caption"></figcaption></figure>' +
		'<p class="lightbox__count" aria-live="polite"></p>' +
		'<button type="button" class="lightbox__btn lightbox__close" aria-label="Luk"><i class="ph-bold ph-x" aria-hidden="true"></i></button>' +
		'<button type="button" class="lightbox__btn lightbox__prev" aria-label="Forrige billede"><i class="ph-bold ph-caret-left" aria-hidden="true"></i></button>' +
		'<button type="button" class="lightbox__btn lightbox__next" aria-label="Næste billede"><i class="ph-bold ph-caret-right" aria-hidden="true"></i></button>';
	document.body.appendChild(dialog);

	var bigImg = dialog.querySelector('.lightbox__img');
	var caption = dialog.querySelector('.lightbox__caption');
	var count = dialog.querySelector('.lightbox__count');
	var items = [], index = 0, opener = null;

	function show(i) {
		index = (i + items.length) % items.length;
		var img = items[index];
		dialog.classList.add('is-loading');
		bigImg.onload = function () { dialog.classList.remove('is-loading'); };
		bigImg.src = fullSrc(img);
		bigImg.alt = img.alt || '';
		var cap = img.closest('figure') && img.closest('figure').querySelector('figcaption');
		caption.textContent = cap ? cap.textContent : '';
		count.textContent = (index + 1) + ' / ' + items.length;
		dialog.classList.toggle('is-single', items.length < 2);
		// Preload neighbours so stepping through feels instant.
		[index + 1, index - 1].forEach(function (n) {
			var p = items[(n + items.length) % items.length];
			if (p) { var pre = new Image(); pre.src = fullSrc(p); }
		});
	}

	function open(list, i, from) {
		items = list; opener = from;
		show(i);
		dialog.showModal();
		document.documentElement.classList.add('lightbox-open');
	}

	function close() { dialog.close(); }

	dialog.addEventListener('close', function () {
		document.documentElement.classList.remove('lightbox-open');
		bigImg.removeAttribute('src');
		if (opener) opener.focus();
	});

	dialog.querySelector('.lightbox__close').addEventListener('click', close);
	dialog.querySelector('.lightbox__prev').addEventListener('click', function () { show(index - 1); });
	dialog.querySelector('.lightbox__next').addEventListener('click', function () { show(index + 1); });
	// Click on the dark backdrop (not the image or buttons) closes.
	dialog.addEventListener('click', function (e) {
		if (e.target === dialog || e.target.classList.contains('lightbox__figure')) close();
	});
	dialog.addEventListener('keydown', function (e) {
		if (e.key === 'ArrowRight') { e.preventDefault(); show(index + 1); }
		if (e.key === 'ArrowLeft') { e.preventDefault(); show(index - 1); }
	});

	// Swipe on touch screens.
	var startX = null;
	dialog.addEventListener('touchstart', function (e) { startX = e.touches[0].clientX; }, { passive: true });
	dialog.addEventListener('touchend', function (e) {
		if (startX === null) return;
		var dx = e.changedTouches[0].clientX - startX;
		if (Math.abs(dx) > 50) show(index + (dx < 0 ? 1 : -1));
		startX = null;
	});

	galleries.forEach(function (gallery) {
		// Images that already link somewhere keep their link.
		var imgs = Array.prototype.slice.call(gallery.querySelectorAll('img')).filter(function (img) { return !img.closest('a'); });
		imgs.forEach(function (img, i) {
			img.classList.add('lightbox-trigger');
			img.setAttribute('tabindex', '0');
			img.setAttribute('role', 'button');
			img.setAttribute('aria-label', 'Vis billedet stort' + (img.alt ? ': ' + img.alt : ''));
			img.addEventListener('click', function () { open(imgs, i, img); });
			img.addEventListener('keydown', function (e) {
				if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); open(imgs, i, img); }
			});
		});
	});
})();
