"""WordPress PHP code templates."""
from __future__ import annotations

# WordPress PHP Class Template
WORDPRESS_PHP_CLASS = '''<?php
/**
 * {{ description }}
 *
 * @package {{ package }}
 * @version {{ version }}
 */

{% if namespace -%}
namespace {{ namespace }};

{% endif -%}
/**
 * {{ class_name|title }} class.
 *
 * @class {{ class_name }}
 */
class {{ class_name }}{% if extends %} extends {{ extends }}{% endif %} {
{%- for method in methods %}

	/**
	 * {{ method.description }}
	 *
{%- for param in method.params %}
	 * @param {{ param.type|default('mixed') }}  ${{ param.name }} {{ param.description|default('') }}
{%- endfor %}
	 * @return {{ method.return_type|default('void') }}
	 */
	public{% if method.static %} static{% endif %} function {{ method.name|snake_case }}( {% for param in method.params %}${{ param.name }}{% if not loop.last %}, {% endif %}{% endfor %} ) {
		// TODO: Implement {{ method.name|snake_case }}
	}
{%- endfor %}
}
'''

# WordPress PHP Function Template
WORDPRESS_PHP_FUNCTION = '''<?php
/**
 * {{ description }}
 *
 * @package {{ package }}
 * @version {{ version }}
 */

/**
 * {{ function_name|title }} function.
 *
 * {{ long_description|default('') }}
 *
{%- for param in params %}
 * @param {{ param.type|default('mixed') }}  ${{ param.name }} {{ param.description|default('') }}
{%- endfor %}
 * @return {{ return_type|default('void') }}
 */
function {{ function_name|snake_case }}( {% for param in params %}${{ param.name }}{% if not loop.last %}, {% endif %}{% endfor %} ) {
	// TODO: Implement {{ function_name|snake_case }}
}
'''

# WordPress Hook (Action/Filter) Template
WORDPRESS_HOOK = '''<?php
/**
 * {{ description }}
 *
 * @package {{ package }}
 * @version {{ version }}
 */

/**
 * {{ hook_name|title }} hook.
 *
 * {% if hook_type == 'action' %}
 * Fires {{ description }}.
 * {% else %}
 * Filters {{ description }}.
 * {% endif %}
 *
 * {% for param in params %}
 * @param {{ param.type|default('mixed') }}  ${{ param.name }} {{ param.description|default('') }}
 * {% endfor %}
 * {% if hook_type == 'filter' %}
 * @return {{ return_type|default('mixed') }} Filtered value.
 * {% endif %}
 */
{% if hook_type == 'action' %}
do_action( '{{ hook_name }}' {% for param in params %}, ${{ param.name }}{% endfor %} );
{% else %}
$result = apply_filters( '{{ hook_name }}', $value {% for param in params %}, ${{ param.name }}{% endfor %} );
{% endif %}
'''

# WordPress Nonce Form Template
WORDPRESS_NONCE_FORM = '''<?php
/**
 * Nonce verification for {{ description }}.
 *
 * @package {{ package }}
 * @version {{ version }}
 */

// Verify nonce
if ( ! isset( $_POST['{{ nonce_field }}'] ) || ! wp_verify_nonce( $_POST['{{ nonce_field }}'], '{{ nonce_action }}' ) ) {
	wp_die( 'Security check failed' );
}

// Sanitize and process form data
{% for field in fields %}
${{ field.name }} = isset( $_POST['{{ field.key }}'] ) ? sanitize_text_field( $_POST['{{ field.key }}'] ) : '';
{% endfor %}

// TODO: Process data
'''

TEMPLATES = {
    "wordpress_php_class.php.j2": WORDPRESS_PHP_CLASS,
    "wordpress_php_function.php.j2": WORDPRESS_PHP_FUNCTION,
    "wordpress_hook.php.j2": WORDPRESS_HOOK,
    "wordpress_nonce.php.j2": WORDPRESS_NONCE_FORM,
}
