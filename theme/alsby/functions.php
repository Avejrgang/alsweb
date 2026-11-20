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
	wp_enqueue_style( 'alsby', get_theme_file_uri( 'assets/theme.css' ), array(), wp_get_theme()->get( 'Version' ) );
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
