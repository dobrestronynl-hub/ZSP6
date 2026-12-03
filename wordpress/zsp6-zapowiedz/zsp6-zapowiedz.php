<?php
/**
 * Plugin Name: ZSP6 — zapowiedź nowej strony
 * Description: Opcjonalny, przejściowy szablon wyłącznie dla strony głównej ZSP6.
 * Version: 0.3.0
 * Requires at least: 6.0
 * Requires PHP: 7.4
 * License: GPL-2.0-or-later
 * Text Domain: zsp6-zapowiedz
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

final class ZSP6_Zapowiedz {
	const VERSION = '0.3.0';
	const LIVE_OPTION = 'zsp6_zapowiedz_live';
	const PREVIEW_FLAG = 'zsp6_preview';
	const PREVIEW_NONCE = 'zsp6_preview_nonce';
	const PREVIEW_ACTION = 'zsp6_zapowiedz_preview';
	const MODE_ACTION = 'zsp6_zapowiedz_set_mode';

	private static $template_selected = false;
	private static $content = null;
	private static $private_preview = false;

	public static function init() {
		// Set the page-cache opt-out as early as an ordinary plugin can run.
		if ( self::has_preview_flag() && ! defined( 'DONOTCACHEPAGE' ) ) {
			define( 'DONOTCACHEPAGE', true );
		}
		add_action( 'template_redirect', array( __CLASS__, 'prepare_preview' ), 0 );
		add_filter( 'redirect_canonical', array( __CLASS__, 'preview_canonical' ), 10, 2 );
		add_filter( 'wp_robots', array( __CLASS__, 'preview_robots' ), 100 );
		add_filter( 'template_include', array( __CLASS__, 'select_template' ), 99 );
		add_action( 'wp_enqueue_scripts', array( __CLASS__, 'enqueue_assets' ), 100 );
		add_filter( 'body_class', array( __CLASS__, 'body_classes' ), 100 );
		add_filter( 'wp_get_custom_css', array( __CLASS__, 'filter_custom_css' ), 100, 2 );
		add_action( 'admin_menu', array( __CLASS__, 'register_settings_page' ) );
		add_action( 'admin_post_' . self::MODE_ACTION, array( __CLASS__, 'save_mode' ) );
	}

	private static function has_preview_flag() {
		return isset( $_GET[ self::PREVIEW_FLAG ] );
	}

	private static function live_enabled() {
		return '1' === get_option( self::LIVE_OPTION, '0' );
	}

	/** Activation always starts in private review mode, including reactivation. */
	public static function activate() {
		delete_option( self::LIVE_OPTION );
	}

	public static function deactivate() {
		delete_option( self::LIVE_OPTION );
		self::purge_homepage();
	}

	private static function purge_homepage() {
		// Official LiteSpeed API: purge this URL only; no-op without that plugin.
		do_action( 'litespeed_purge_url', home_url( '/' ) );
	}

	private static function package_available() {
		return is_readable( __DIR__ . '/template.php' )
			&& is_readable( __DIR__ . '/content.php' )
			&& is_readable( __DIR__ . '/assets/zapowiedz.css' )
			&& is_readable( __DIR__ . '/assets/ankieta.js' )
			&& is_readable( __DIR__ . '/assets/logo.webp' );
	}

	/** Keep previews, pagination and all non-front-page requests unchanged. */
	private static function matches_request() {
		return ! is_admin()
			&& is_front_page()
			&& ! is_paged()
			&& ! is_feed()
			&& ! is_embed()
			&& ! is_search()
			&& ! is_preview()
			&& ! is_customize_preview()
			&& ! is_404()
			&& ! is_trackback();
	}

	/** Authorize the private front-page preview before canonical redirects/output. */
	public static function prepare_preview() {
		if ( ! self::has_preview_flag() ) {
			return;
		}

		// Also protect denied/expired requests from page and intermediary caches.
		if ( headers_sent() ) {
			wp_die( 'Nie można bezpiecznie otworzyć podglądu: odpowiedź strony rozpoczęła się przed ustawieniem ochrony cache.', 'Podgląd niedostępny', array( 'response' => 403 ) );
		}
		nocache_headers();
		header( 'Cache-Control: no-store, no-cache, must-revalidate, max-age=0, private', true );
		header( 'X-Robots-Tag: noindex, nofollow, noarchive', true );
		header( 'Referrer-Policy: no-referrer', true );
		do_action( 'litespeed_control_set_nocache', 'ZSP6 administrator preview' );

		// A flag on another route never changes that route's template.
		if ( ! self::matches_request() ) {
			return;
		}

		$flag = isset( $_GET[ self::PREVIEW_FLAG ] ) && is_string( $_GET[ self::PREVIEW_FLAG ] )
			? wp_unslash( $_GET[ self::PREVIEW_FLAG ] ) : '';
		$nonce = isset( $_GET[ self::PREVIEW_NONCE ] ) && is_string( $_GET[ self::PREVIEW_NONCE ] )
			? wp_unslash( $_GET[ self::PREVIEW_NONCE ] ) : '';

		if ( '1' !== $flag || ! current_user_can( 'manage_options' )
			|| ! wp_verify_nonce( $nonce, self::PREVIEW_ACTION ) ) {
			wp_die(
				'Podgląd wymaga zalogowania jako administrator i aktualnego linku z Ustawienia → ZSP6 zapowiedź.',
				'Podgląd niedostępny',
				array( 'response' => 403 )
			);
		}

		self::$private_preview = true;
	}

	public static function preview_canonical( $redirect_url, $requested_url ) {
		return self::$private_preview ? false : $redirect_url;
	}

	public static function preview_robots( $robots ) {
		if ( self::has_preview_flag() ) {
			unset( $robots['index'], $robots['follow'] );
			$robots['noindex'] = true;
			$robots['nofollow'] = true;
			$robots['noarchive'] = true;
		}
		return $robots;
	}

	/** Read only the trusted, guarded fragment shipped in this plugin directory. */
	private static function read_content() {
		if ( null === self::$content ) {
			$path = __DIR__ . '/content.php';
			self::$content = '';

			if ( is_readable( $path ) ) {
				ob_start();
				include $path;
				$content = ob_get_clean();
				if ( is_string( $content ) ) {
					self::$content = $content;
				}
			}
		}

		return self::$content;
	}

	public static function select_template( $original_template ) {
		self::$template_selected = false;
		$template = __DIR__ . '/template.php';

		if ( ! self::matches_request()
			|| ( ! self::$private_preview && ! self::live_enabled() )
			|| ! self::package_available()
			|| '' === trim( self::read_content() ) ) {
			return $original_template;
		}

		self::$template_selected = true;
		return $template;
	}

	public static function register_settings_page() {
		add_options_page(
			'ZSP6 zapowiedź',
			'ZSP6 zapowiedź',
			'manage_options',
			'zsp6-zapowiedz',
			array( __CLASS__, 'render_settings_page' )
		);
	}

	public static function render_settings_page() {
		if ( ! current_user_can( 'manage_options' ) ) {
			wp_die( 'Brak uprawnień.', 'Brak dostępu', array( 'response' => 403 ) );
		}

		$live = self::live_enabled();
		$preview_url = wp_nonce_url(
			add_query_arg( self::PREVIEW_FLAG, '1', home_url( '/' ) ),
			self::PREVIEW_ACTION,
			self::PREVIEW_NONCE
		);
		?>
		<div class="wrap">
			<h1>ZSP6 — zapowiedź nowej strony</h1>
			<p><strong>Status publicznej strony głównej:</strong>
				<?php echo $live ? 'zapowiedź włączona' : 'dotychczasowa wersja — zapowiedź wyłączona'; ?>
			</p>
			<?php if ( ! self::package_available() ) : ?>
				<div class="notice notice-error"><p>Paczka jest niekompletna. Brakuje szablonu, chronionego fragmentu lub zasobów. Publiczne włączenie jest zablokowane; uzupełnij paczkę przed testem.</p></div>
			<?php endif; ?>
			<p>Podgląd jest dostępny wyłącznie dla zalogowanego administratora z aktualnym linkiem. Otwarcie podglądu nie zmienia strony dla odwiedzających.</p>
			<p><a class="button button-primary" href="<?php echo esc_url( $preview_url ); ?>" target="_blank" rel="noopener noreferrer">Otwórz prywatny podgląd strony głównej</a></p>
			<h2>Publikacja po akceptacji</h2>
			<p>Przełączenie poniżej zmienia publiczną stronę główną. Pozostałe podstrony korzystają z obecnego motywu. Po zmianie wyczyść cache strony i sprawdź wynik po wylogowaniu.</p>
			<form method="post" action="<?php echo esc_url( admin_url( 'admin-post.php' ) ); ?>">
				<input type="hidden" name="action" value="<?php echo esc_attr( self::MODE_ACTION ); ?>">
				<input type="hidden" name="mode" value="<?php echo $live ? 'off' : 'on'; ?>">
				<?php wp_nonce_field( self::MODE_ACTION, 'zsp6_mode_nonce' ); ?>
				<?php submit_button( $live ? 'Wyłącz zapowiedź publiczną' : 'Włącz zapowiedź publiczną', 'secondary' ); ?>
			</form>
			<h2>Powrót do poprzedniego widoku</h2>
			<p>Wyłącz zapowiedź przyciskiem powyżej albo przejdź do Wtyczki → Zainstalowane wtyczki i dezaktywuj „ZSP6 — zapowiedź nowej strony”. Następnie wyczyść cache. Dezaktywacja wyłącza także zapisany tryb publiczny, więc kolejna aktywacja zacznie się od prywatnego podglądu.</p>
		</div>
		<?php
	}

	/** Only an explicit administrator POST may change the publication state. */
	public static function save_mode() {
		if ( ! isset( $_SERVER['REQUEST_METHOD'] ) || 'POST' !== $_SERVER['REQUEST_METHOD'] ) {
			wp_die( 'Wymagane żądanie POST.', 'Nieprawidłowe żądanie', array( 'response' => 405 ) );
		}
		if ( ! current_user_can( 'manage_options' ) ) {
			wp_die( 'Brak uprawnień.', 'Brak dostępu', array( 'response' => 403 ) );
		}

		$nonce = isset( $_POST['zsp6_mode_nonce'] ) && is_string( $_POST['zsp6_mode_nonce'] )
			? wp_unslash( $_POST['zsp6_mode_nonce'] ) : '';
		if ( ! wp_verify_nonce( $nonce, self::MODE_ACTION ) ) {
			wp_die( 'Sesja formularza wygasła. Wróć do ustawień i spróbuj ponownie.', 'Nieprawidłowy formularz', array( 'response' => 403 ) );
		}

		$mode = isset( $_POST['mode'] ) && is_string( $_POST['mode'] ) ? wp_unslash( $_POST['mode'] ) : '';
		if ( ! in_array( $mode, array( 'on', 'off' ), true ) ) {
			wp_die( 'Nieprawidłowy tryb publikacji.', 'Nieprawidłowe żądanie', array( 'response' => 400 ) );
		}
		if ( 'on' === $mode && ( ! self::package_available() || '' === trim( self::read_content() ) ) ) {
			wp_die( 'Paczka zapowiedzi jest niekompletna lub pusta. Publiczna strona nie została zmieniona.', 'Publikacja niedostępna', array( 'response' => 409 ) );
		}

		update_option( self::LIVE_OPTION, 'on' === $mode ? '1' : '0', false );
		self::purge_homepage();
		wp_safe_redirect( admin_url( 'options-general.php?page=zsp6-zapowiedz' ), 303 );
		exit;
	}

	/** Suppress the legacy theme's Additional CSS only for our selected template. */
	public static function filter_custom_css( $css, $stylesheet ) {
		if ( self::$template_selected && $stylesheet === get_stylesheet() ) {
			return '';
		}
		return $css;
	}

	/** This standalone shell has no Twenty Fourteen #masthead element. */
	public static function body_classes( $classes ) {
		if ( self::$template_selected && 'twentyfourteen' === get_template() ) {
			// These flags trigger fixed-header CSS or JS that dereferences #masthead.
			return array_values( array_diff( $classes, array( 'header-image', 'masthead-fixed' ) ) );
		}

		return $classes;
	}

	public static function enqueue_assets() {
		if ( ! self::$template_selected ) {
			return;
		}

		$stylesheet = __DIR__ . '/assets/zapowiedz.css';
		$modified   = filemtime( $stylesheet );

		wp_enqueue_style(
			'zsp6-zapowiedz',
			plugins_url( 'assets/zapowiedz.css', __FILE__ ),
			array(),
			false !== $modified ? (string) $modified : self::VERSION
		);

		$survey_modified = filemtime( __DIR__ . '/assets/ankieta.js' );
		wp_enqueue_script(
			'zsp6-ankieta',
			plugins_url( 'assets/ankieta.js', __FILE__ ),
			array(),
			false !== $survey_modified ? (string) $survey_modified : self::VERSION,
			true
		);
		wp_script_add_data( 'zsp6-ankieta', 'strategy', 'defer' );
	}

	public static function render_content() {
		$assets_url = esc_url( plugins_url( 'assets/', __FILE__ ) );
		$content = str_replace( 'zsp6-home/assets/', $assets_url, self::read_content() );

		// Trusted static markup shipped with this plugin, never request or editor input.
		// phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped
		echo $content;
	}
}

ZSP6_Zapowiedz::init();
register_activation_hook( __FILE__, array( 'ZSP6_Zapowiedz', 'activate' ) );
register_deactivation_hook( __FILE__, array( 'ZSP6_Zapowiedz', 'deactivate' ) );
