<?php
/** Standalone document shell; the current theme's PHP templates stay untouched. */
if ( ! defined( 'ABSPATH' ) ) {
	exit;
}
?>
<!doctype html>
<html <?php language_attributes(); ?>>
<head>
	<meta charset="<?php bloginfo( 'charset' ); ?>">
	<meta name="viewport" content="width=device-width, initial-scale=1">
	<?php if ( ! current_theme_supports( 'title-tag' ) ) : ?>
		<title><?php echo esc_html( wp_get_document_title() ); ?></title>
	<?php endif; ?>
	<?php wp_head(); ?>
</head>
<body <?php body_class( 'zsp6-preview' ); ?>>
	<?php wp_body_open(); ?>
	<?php ZSP6_Zapowiedz::render_content(); ?>
	<?php wp_footer(); ?>
</body>
</html>
