"""NestJS TypeScript code templates."""
from __future__ import annotations

# NestJS Service Template
NESTJS_SERVICE = '''import { Injectable } from '@nestjs/common';

/**
 * {{ description }}
 */
@Injectable()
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

# NestJS Controller Template
NESTJS_CONTROLLER = '''import { Controller, Get, Post, Body, Param, Delete, Put } from '@nestjs/common';
import { {{ service_class }}Service } from './{{ service_file }}.service';

/**
 * {{ description }}
 */
@Controller('{{ route_prefix }}')
export class {{ class_name }}Controller {
  constructor(private readonly {{ service_variable }}: {{ service_class }}Service) {}
{%- for endpoint in endpoints %}

  /**
   * {{ endpoint.description }}
{%- for param in endpoint.params %}
   * @param {{ param.name }} - {{ param.description|default('') }}
{%- endfor %}
   * @returns {{ endpoint.return_type|default('any') }}
   */
  @{{ endpoint.method|upper }}('{{ endpoint.path }}')
  async {{ endpoint.handler|camel_case }}(
{%- if endpoint.params %}
{%- for param in endpoint.params %}
    {{ param.name }}: {{ param.type|default('any') }},
{%- endfor %}
{%- endif %}
  ): {{ endpoint.return_type|default('any') }} {
    // TODO: Implement {{ endpoint.handler|camel_case }}
    throw new Error('Not implemented');
  }
{%- endfor %}
}
'''

# NestJS Module Template
NESTJS_MODULE = '''import { Module } from '@nestjs/common';
{% if imports -%}
{% for imp in imports %}
import { {{ imp.name }} } from '{{ imp.path }}';
{% endfor %}
{%- endif %}
import { {{ service_class }}Service } from './{{ service_file }}.service';
import { {{ controller_class }}Controller } from './{{ controller_file }}.controller';

/**
 * {{ description }}
 */
@Module({
  {%- if imports %}
  imports: [{% for imp in imports %}{{ imp.name }}{% if not loop.last %}, {% endif %}{% endfor %}],
  {%- endif %}
  controllers: [{{ controller_class }}Controller],
  providers: [{{ service_class }}Service],
  {%- if exports %}
  exports: [{{ service_class }}Service],
  {%- endif %}
})
export class {{ class_name }}Module {}
'''

# NestJS Decorator Template
NESTJS_DECORATOR = '''import { SetMetadata } from '@nestjs/common';

export const {{ decorator_name|upper }} = ({{ decorator_args|default('') }}) =>
  SetMetadata('{{ decorator_key }}', {{ decorator_args|default('true') }});
'''

# NestJS Interface/DTO Template
NESTJS_DTO = '''/**
 * {{ description }}
 */
export class {{ class_name }}Dto {
  {%- for field in fields %}

  /**
   * {{ field.description|default('') }}
   */
  {{ field.name }}: {{ field.type|default('any') }};
  {%- endfor %}
}
'''

# NestJS Guard Template
NESTJS_GUARD = '''import { Injectable, CanActivate, ExecutionContext } from '@nestjs/common';
import { Observable } from 'rxjs';

/**
 * {{ description }}
 */
@Injectable()
export class {{ class_name }}Guard implements CanActivate {
  canActivate(
    context: ExecutionContext,
  ): boolean | Promise<boolean> | Observable<boolean> {
    // TODO: Implement {{ class_name }} guard logic
    return true;
  }
}
'''

TEMPLATES = {
    "nestjs_service.ts.j2": NESTJS_SERVICE,
    "nestjs_controller.ts.j2": NESTJS_CONTROLLER,
    "nestjs_module.ts.j2": NESTJS_MODULE,
    "nestjs_decorator.ts.j2": NESTJS_DECORATOR,
    "nestjs_dto.ts.j2": NESTJS_DTO,
    "nestjs_guard.ts.j2": NESTJS_GUARD,
}
