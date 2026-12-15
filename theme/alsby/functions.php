<?php
/**
 * Als By theme setup.
 */

defined( 'ABSPATH' ) || exit;

add_action( 'after_setup_theme', function () {
	add_theme_support( 'editor-styles' );
	add_theme_support( 'responsive-embeds' );
	remove_theme_support( 'core-block-patterns' );
	add_editor_style( 'assets/theme.css' );
} );

// Phosphor icons (served by the alsby-phosphor-icons mu-plugin) in the block editor as well.
add_action( 'enqueue_block_assets', function () {
	if ( ! is_admin() || ! function_exists( 'alsby_phosphor_weights' ) ) {
		return;
	}
	$w    = alsby_phosphor_weights();
	$base = $w['_base'];
	unset( $w['_base'] );
	foreach ( $w as $name => list( , $dir ) ) {
		wp_enqueue_style( "alsby-$name-editor", "$base/$dir/style.css", array(), ALSBY_PHOSPHOR_VER );
	}
} );

// Theme stylesheet on the front end.
add_action( 'wp_enqueue_scripts', function () {
	wp_enqueue_style( 'alsby', get_theme_file_uri( 'assets/theme.css' ), array(), (string) filemtime( get_theme_file_path( 'assets/theme.css' ) ) );
} );

// Anchor for the footer's "Til toppen" link.
add_action( 'wp_body_open', function () {
	echo '<span id="top"></span>';
} );

// Privacy: serve YouTube embeds from the no-cookie domain.
add_filter( 'embed_oembed_html', function ( $html ) {
	return str_replace( 'youtube.com/embed/', 'youtube-nocookie.com/embed/', $html );
} );

// Contact Form 7: only load its CSS/JS on pages that contain a form.
add_filter( 'wpcf7_load_js', '__return_false' );
add_filter( 'wpcf7_load_css', '__return_false' );
add_action( 'wp_enqueue_scripts', function () {
	$post = get_post();
	if ( ! is_singular() || ! $post || ! has_shortcode( $post->post_content, 'contact-form-7' ) ) {
		return;
	}
	if ( function_exists( 'wpcf7_enqueue_scripts' ) ) {
		wpcf7_enqueue_scripts();
	}
	if ( function_exists( 'wpcf7_enqueue_styles' ) ) {
		wpcf7_enqueue_styles();
	}
}, 20 );

/**
 * Population of Als from Statistics Denmark (table BY1, area 846-10626 Als).
 * Cached for a week; the last good value is kept as a fallback if the API is down.
 *
 * Usage: [alsby_population] -> "894", [alsby_population part="year"] -> "2026".
 */
function alsby_population_data() {
	$cached = get_transient( 'alsby_population' );
	if ( is_array( $cached ) ) {
		return $cached;
	}
	$fallback = get_option( 'alsby_population_last', array( 'number' => 894, 'year' => 2026 ) );
	$response = wp_remote_post( 'https://api.statbank.dk/v1/data', array(
		'timeout' => 8,
		'headers' => array( 'Content-Type' => 'application/json' ),
		'body'    => wp_json_encode( array(
			'table'     => 'BY1',
			'format'    => 'CSV',
			'lang'      => 'da',
			'variables' => array(
				array( 'code' => 'BYER', 'values' => array( '84610626' ) ),
				array( 'code' => 'Tid', 'values' => array( '(1)' ) ), // latest year only
			),
		) ),
	) );
	$data = $fallback;
	if ( ! is_wp_error( $response ) && 200 === wp_remote_retrieve_response_code( $response ) ) {
		$lines = array_filter( array_map( 'trim', explode( "\n", wp_remote_retrieve_body( $response ) ) ) );
		$row   = str_getcsv( (string) end( $lines ), ';' );
		if ( 3 === count( $row ) && ctype_digit( $row[1] ) && ctype_digit( $row[2] ) ) {
			$data = array( 'number' => (int) $row[2], 'year' => (int) $row[1] );
			update_option( 'alsby_population_last', $data, false );
		}
	}
	// Cache a week on success, an hour if we had to fall back.
	set_transient( 'alsby_population', $data, $data === $fallback ? HOUR_IN_SECONDS : WEEK_IN_SECONDS );
	return $data;
}

add_shortcode( 'alsby_population', function ( $atts ) {
	$atts = shortcode_atts( array( 'part' => 'number' ), $atts );
	$data = alsby_population_data();
	return 'year' === $atts['part'] ? (string) $data['year'] : number_format_i18n( $data['number'] );
} );

/**
 * Header switcher (design preview): a button bottom-left on the front page that swaps
 * between the classic hero and the video hero. Remove or set to false before go-live
 * if only one header should remain.
 */
const ALSBY_HEADER_SWITCH = true;

add_action( 'wp_head', function () {
	if ( ! is_front_page() ) {
		return;
	}
	// Set the mode before paint to avoid a flash of the wrong header.
	echo "<script>(function(){var m='video';try{m=localStorage.getItem('alsby-header')||m}catch(e){}document.documentElement.setAttribute('data-header',m)})();</script>\n";
}, 1 );

add_action( 'wp_enqueue_scripts', function () {
	if ( is_front_page() ) {
		wp_enqueue_script( 'alsby-header', get_theme_file_uri( 'assets/header.js' ), array(), wp_get_theme()->get( 'Version' ), array( 'in_footer' => true, 'strategy' => 'defer' ) );
	}
} );

add_action( 'wp_footer', function () {
	if ( ! ALSBY_HEADER_SWITCH || ! is_front_page() ) {
		return;
	}
	echo '<button type="button" class="header-switch"><i class="ph-bold ph-swap" aria-hidden="true"></i><span>Header:</span> <strong class="header-switch__label">Video</strong></button>';
} );

/**
 * Logo: replace the site title (header and footer) with the inline Als By SVG logo.
 * Inline so CSS can recolour it: white/orange on dark backgrounds, dark green on white.
 */
add_filter( 'render_block_core/site-title', function ( $html, $block ) {
	$class = isset( $block['attrs']['className'] ) ? $block['attrs']['className'] : '';
	// Header uses its own version (V3), the footer keeps the main logo.
	$file = false !== strpos( $class, 'site-brand--header' ) ? 'assets/alsby-logo-header.svg' : 'assets/alsby-logo.svg';
	$svg  = file_get_contents( get_theme_file_path( $file ) );
	if ( ! $svg ) {
		return $html;
	}
	return sprintf(
		'<div class="wp-block-site-title %s"><a href="%s" rel="home" class="alsby-logo-link">%s</a></div>',
		esc_attr( $class ),
		esc_url( home_url( '/' ) ),
		$svg
	);
}, 10, 2 );

/**
 * Favicon: theme SVG icon with PNG fallbacks. Replaces the old Site Icon (ID 613) output
 * without deleting it from the media library.
 */
remove_action( 'wp_head', 'wp_site_icon', 99 );
add_action( 'wp_head', function () {
	$v = (string) filemtime( get_theme_file_path( 'assets/favicon.svg' ) );
	printf( '<link rel="icon" href="%s" type="image/svg+xml">' . "\n", esc_url( get_theme_file_uri( 'assets/favicon.svg' ) . '?v=' . $v ) );
	printf( '<link rel="icon" href="%s" type="image/png" sizes="32x32">' . "\n", esc_url( get_theme_file_uri( 'assets/favicon-32.png' ) . '?v=' . $v ) );
	printf( '<link rel="apple-touch-icon" href="%s">' . "\n", esc_url( get_theme_file_uri( 'assets/apple-touch-icon.png' ) . '?v=' . $v ) );
}, 99 );

// Lightbox for galleries: only loaded on pages that contain a gallery block.
add_action( 'wp_enqueue_scripts', function () {
	$post = get_post();
	if ( is_singular() && $post && has_block( 'core/gallery', $post ) ) {
		wp_enqueue_script( 'alsby-lightbox', get_theme_file_uri( 'assets/lightbox.js' ), array(), wp_get_theme()->get( 'Version' ), array( 'in_footer' => true, 'strategy' => 'defer' ) );
	}
} );

// Pages with a centred headline + intro: Kalender, Aviser, Nyheder, Billetsalg, Overnatning, Institutioner, Foreninger, Vandrestier, Kontakt.
add_filter( 'body_class', function ( $classes ) {
	if ( is_home() || is_page( array( 1056, 807, 56, 2000, 759, 297, 293, 1790, 73 ) ) ) {
		$classes[] = 'intro-centered';
	}
	return $classes;
} );

// Conventus ticket boxes: hide past events + styling hooks – on pages with a billetserie embed.
add_action( 'wp_enqueue_scripts', function () {
	$post = get_post();
	if ( ! is_singular() || ! $post || false === strpos( $post->post_content, 'billetserie.php' ) ) {
		return;
	}
	$file = 'assets/tickets.js';
	wp_enqueue_script( 'alsby-tickets', get_theme_file_uri( $file ), array(), (string) filemtime( get_theme_file_path( $file ) ), array( 'in_footer' => true ) );
} );

// AED map (Leaflet, self-hosted) on pages that contain .aed-map – currently Nyttig info (307).
add_action( 'wp_enqueue_scripts', function () {
	$post = get_post();
	if ( ! is_singular() || ! $post || false === strpos( $post->post_content, 'aed-map' ) ) {
		return;
	}
	$v = (string) filemtime( get_theme_file_path( 'assets/aed-map.js' ) );
	wp_enqueue_style( 'leaflet', get_theme_file_uri( 'assets/vendor/leaflet/leaflet.css' ), array(), '1.9.4' );
	wp_enqueue_script( 'leaflet', get_theme_file_uri( 'assets/vendor/leaflet/leaflet.js' ), array(), '1.9.4', array( 'in_footer' => true ) );
	wp_enqueue_script( 'alsby-aed-map', get_theme_file_uri( 'assets/aed-map.js' ), array( 'leaflet' ), $v, array( 'in_footer' => true ) );
} );
