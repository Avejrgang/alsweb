<?php
/**
 * Plugin Name: AlsBy – Phosphor Icons
 * Description: Adds Phosphor Icons (Regular, Bold, Fill; v2.1.2, MIT) to Elementor's icon picker and loads them from this server (no CDN).
 * Version: 1.0.0
 */

defined( 'ABSPATH' ) || exit;

const ALSBY_PHOSPHOR_VER = '2.1.2';

function alsby_phosphor_weights() {
	$base = content_url( 'mu-plugins/alsby-phosphor-icons' );
	return array(
		'phosphor'      => array( 'Phosphor',        'regular', 'ph',      'ph ph-phosphor-logo' ),
		'phosphor-bold' => array( 'Phosphor Bold',   'bold',    'ph-bold', 'ph-bold ph-phosphor-logo' ),
		'phosphor-fill' => array( 'Phosphor Fill',   'fill',    'ph-fill', 'ph-fill ph-phosphor-logo' ),
	) + array( '_base' => $base );
}

// Register the three weights as icon libraries in Elementor's icon picker.
add_filter( 'elementor/icons_manager/additional_tabs', function ( $tabs ) {
	$w    = alsby_phosphor_weights();
	$base = $w['_base'];
	unset( $w['_base'] );
	foreach ( $w as $name => list( $label, $dir, $display_prefix, $label_icon ) ) {
		$tabs[ $name ] = array(
			'name'          => $name,
			'label'         => $label,
			'url'           => "$base/$dir/style.css",
			'enqueue'       => array( "$base/$dir/style.css" ),
			'prefix'        => 'ph-',
			'displayPrefix' => $display_prefix,
			'labelIcon'     => $label_icon,
			'ver'           => ALSBY_PHOSPHOR_VER,
			'fetchJson'     => "$base/$dir/icons.json",
			'native'        => false,
		);
	}
	return $tabs;
} );

// Load the stylesheets on the public site (fonts are only downloaded for icons actually shown).
add_action( 'wp_enqueue_scripts', function () {
	$w    = alsby_phosphor_weights();
	$base = $w['_base'];
	unset( $w['_base'] );
	foreach ( $w as $name => list( , $dir ) ) {
		wp_enqueue_style( "alsby-$name", "$base/$dir/style.css", array(), ALSBY_PHOSPHOR_VER );
	}
} );
