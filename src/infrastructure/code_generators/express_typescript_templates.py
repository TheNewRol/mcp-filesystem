"""Express TypeScript code templates."""
from __future__ import annotations

# Express Controller Template
EXPRESS_CONTROLLER = '''import { Request, Response, NextFunction } from 'express';

/**
 * {{ description }}
 */
export class {{ class_name }}Controller {
{%- for method in methods %}

  /**
   * {{ method.description }}
{%- for param in method.params %}
   * @param {{ param.name }} - {{ param.description|default('') }}
{%- endfor %}
   * @returns {{ method.return_type|default('void') }}
   */
  {{ method.name|camel_case }} = async (
    req: Request,
    res: Response,
    next: NextFunction,
  ): Promise<void> => {
    try {
      // TODO: Implement {{ method.name|camel_case }}
      res.status(200).json({ message: 'Not implemented' });
    } catch (error) {
      next(error);
    }
  };
{%- endfor %}
}
'''

# Express Middleware Template
EXPRESS_MIDDLEWARE = '''import { Request, Response, NextFunction } from 'express';

/**
 * {{ description }}
 */
export const {{ function_name|camel_case }} = (
  req: Request,
  res: Response,
  next: NextFunction,
): void => {
  try {
    // TODO: Implement {{ function_name|camel_case }} middleware logic
    next();
  } catch (error) {
    next(error);
  }
};
'''

# Express Route Handler Template
EXPRESS_ROUTE = '''import { Router, Request, Response, NextFunction } from 'express';
{% if controller_import -%}
import { {{ controller_class }} } from '{{ controller_path }}';
{% endif -%}

const router = Router();
{% if controller_import -%}
const {{ controller_variable }} = new {{ controller_class }}();
{% endif %}

/**
 * {{ description }}
 */
{%- for route in routes %}

/**
 * {{ route.description }}
 */
router.{{ route.method|lower }}('{{ route.path }}', {{ controller_variable }}.{{ route.handler|camel_case }});
{%- endfor %}

export default router;
'''

# Express Error Handler Template
EXPRESS_ERROR_HANDLER = '''import { Request, Response, NextFunction } from 'express';

/**
 * {{ description }}
 */
export const {{ function_name|camel_case }} = (
  error: Error,
  req: Request,
  res: Response,
  next: NextFunction,
): void => {
  // TODO: Implement error handling logic
  const status = (error as any).status || 500;
  const message = error.message || 'Internal Server Error';

  res.status(status).json({
    error: {
      status,
      message,
    },
  });
};
'''

# Express Service Template (Business Logic)
EXPRESS_SERVICE = '''/**
 * {{ description }}
 */
export class {{ class_name }}Service {
{%- for method in methods %}

  /**
   * {{ method.description }}
{%- for param in method.params %}
   * @param {{ param.name }} - {{ param.description|default('') }}
{%- endfor %}
   * @returns {{ method.return_type|default('Promise<any>') }}
   */
  async {{ method.name|camel_case }}(
{%- for param in method.params %}
    {{ param.name }}: {{ param.type|default('any') }},
{%- endfor %}
  ): {{ method.return_type|default('Promise<any>') }} {
    // TODO: Implement {{ method.name|camel_case }}
    throw new Error('Not implemented');
  }
{%- endfor %}
}
'''

# Express Interface/DTO Template
EXPRESS_DTO = '''/**
 * {{ description }}
 */
export interface {{ class_name }}DTO {
  {%- for field in fields %}

  /**
   * {{ field.description|default('') }}
   */
  {{ field.name }}?: {{ field.type|default('any') }};
  {%- endfor %}
}
'''

# Express App Configuration Template
EXPRESS_APP_CONFIG = '''import express, { Express, Request, Response, NextFunction } from 'express';
{% if middleware_imports -%}
{% for mid in middleware_imports %}
import { {{ mid.name }} } from '{{ mid.path }}';
{% endfor %}
{%- endif %}
{% if route_imports -%}
{% for route in route_imports %}
import {{ route.variable }} from '{{ route.path }}';
{% endfor %}
{%- endif %}

/**
 * {{ description }}
 */
export const createApp = (): Express => {
  const app = express();

  // Middleware
  app.use(express.json());
  app.use(express.urlencoded({ extended: true }));
  {%- for middleware in middlewares %}
  app.use({{ middleware }});
  {%- endfor %}

  // Routes
  {%- for route in route_mounts %}
  app.use('{{ route.prefix }}', {{ route.variable }});
  {%- endfor %}

  // Health check
  app.get('/health', (req: Request, res: Response) => {
    res.json({ status: 'ok' });
  });

  return app;
};
'''

TEMPLATES = {
    "express_controller.ts.j2": EXPRESS_CONTROLLER,
    "express_middleware.ts.j2": EXPRESS_MIDDLEWARE,
    "express_route.ts.j2": EXPRESS_ROUTE,
    "express_error_handler.ts.j2": EXPRESS_ERROR_HANDLER,
    "express_service.ts.j2": EXPRESS_SERVICE,
    "express_dto.ts.j2": EXPRESS_DTO,
    "express_app_config.ts.j2": EXPRESS_APP_CONFIG,
}
