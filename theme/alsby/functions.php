<?php
/**
 * Als By theme setup.
 */

defined( 'ABSPATH' ) || exit;

add_action( 'after_setup_theme', function () {
	add_theme_support( 'editor-styles' );
	add_theme_support( 'responsive-embeds' );
	remove_theme_support( 'core-block-patterns' );
	add_editor_style( 'style.css' );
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
