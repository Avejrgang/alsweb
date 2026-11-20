<?php
/**
 * Plugin Name: AlsBy – No Google Fonts
 * Description: Removes stylesheets loaded from fonts.googleapis.com / fonts.gstatic.com on the public site (GDPR). DM Sans is hosted locally by Elementor instead.
 * Version: 1.0.0
 */

defined( 'ABSPATH' ) || exit;

function alsby_is_google_fonts_src( $src ) {
	return is_string( $src ) && preg_match( '#//fonts\.(googleapis|gstatic)\.com/#i', $src );
}

// Dequeue any enqueued stylesheet that points at Google Fonts (e.g. Photo Gallery's twb-open-sans, bwg_googlefonts*).
add_action( 'wp_print_styles', function () {
	if ( is_admin() ) {
		return;
	}
	$styles = wp_styles();
	foreach ( (array) $styles->queue as $handle ) {
		$src = isset( $styles->registered[ $handle ] ) ? $styles->registered[ $handle ]->src : '';
		if ( alsby_is_google_fonts_src( $src ) ) {
			wp_dequeue_style( $handle );
		}
	}
}, 100 );

// Safety net for styles printed late (e.g. in the footer): drop the <link> tag itself.
add_filter( 'style_loader_tag', function ( $tag, $handle, $href ) {
	return ( ! is_admin() && alsby_is_google_fonts_src( $href ) ) ? '' : $tag;
}, 100, 3 );
