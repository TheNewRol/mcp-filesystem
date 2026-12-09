# mcp-filesystem: Language Support

## Currently Supported Languages

### 1. **Python** ✅
- **Tool**: `files_extract_docstrings`
- **Method**: AST (Abstract Syntax Tree) parsing
- **Extracts**:
  - Functions and their docstrings
  - Classes and methods
  - Parameters with types
  - Return types
  - Full signatures
- **Accuracy**: High (structural analysis)

### 2. **JavaScript** ✅
- **Tool**: `files_extract_docstrings`
- **Method**: JSDoc regex-based parsing
- **Extracts**:
  - Function declarations and expressions
  - Arrow functions
  - Classes and methods
  - JSDoc comments (@param, @return, @deprecated, etc.)
  - Parameter types from JSDoc
- **Accuracy**: Medium-High (pattern matching)

### 3. **PHP** ✅
- **Tool**: `files_extract_docstrings`
- **Method**: PHPDoc regex-based parsing
- **Extracts**:
  - Functions and classes
  - Methods and properties
  - PHPDoc tags (@param, @return, @throws, etc.)
  - Parameter types and descriptions
  - Visibility (public, private, protected)
- **Accuracy**: Medium-High (pattern matching)

### 4. **SQL** ✅
- **Tool**: `files_extract_sql_schema`
- **Method**: Regex + parsing
- **Extracts**:
  - Table names and structure
  - Column definitions (name, type, constraints)
  - Primary keys, foreign keys, indexes
  - Mermaid ER diagram generation
- **Accuracy**: High (structured format)

## NOT Currently Supported

### Languages NOT available for extraction:
- ❌ Ruby / Go / Rust / Kotlin / Swift / Java / C# / C++ / Scala
- ❌ TypeScript (extracts as JavaScript)
- ❌ YAML / JSON / TOML / XML (no docstring concept)

### Features NOT yet available for ANY language:
- ❌ **Code Generation** (new feature needed)
- ❌ **Linting/Formatting** (new feature needed)
- ❌ **Transpilation** (new feature needed)
- ❌ **Type checking** (new feature needed)
- ❌ **Dependency analysis** (new feature needed)

## Proposed: Code Generation Support

### Phase 1: WordPress Standards (Recommended)
Languages to add code generation for:
- **PHP** (WordPress plugins/themes)
- **JavaScript** (WordPress plugins/themes)

### Phase 2: Expansion (Future)
- **Python** (Flask, Django, FastAPI frameworks)
- **Go** (microservices)
- **Rust** (systems programming)
- **TypeScript** (Node.js, React)

## Architecture Decision

### Current Approach (Extraction)
- Uses **Strategy Pattern** (different implementations per language)
- **Infrastructure layer**: `src/infrastructure/extractors/`
- **Features layer**: One tool `files_extract_docstrings` with language parameter

### Proposed Approach (Code Generation)
- Add new **Infrastructure layer**: `src/infrastructure/code_generators/`
- Add **5 new tools**: `files_generate_php_class`, `files_generate_php_function`, etc.
- Keep same **Strategy Pattern** for consistency
- Template-based generation using **Jinja2**

## How to Add New Language Support

### For Extraction (existing):
1. Create `src/infrastructure/extractors/<language>/extractor.py`
2. Implement `<Language>Extractor(DocumentationExtractor)` strategy
3. Add regex patterns or AST logic
4. Register in `DocumentationClient.extract_all()`
5. Add tests

### For Code Generation (new feature):
1. Create `src/infrastructure/code_generators/<language>/generator.py`
2. Implement `<Language>Generator(CodeGeneratorStrategy)` strategy
3. Create `src/templates/<language>/` with Jinja2 templates
4. Implement `<Language>Validator` for linting
5. Create `src/features/generate_<language>_*` tools
6. Register tools in `src/main.py`
7. Add tests

## Recommendation

Given the current state:

### ✅ **Immediate Priority** (2-3 weeks)
Add WordPress code generation for:
- PHP (classes, functions, hooks, nonces)
- JavaScript (modules, classes, event handlers)

This provides **immediate value** for WordPress developers and reuses the extraction infrastructure already in place.

### 📋 **Secondary Priority** (3-4 weeks)
Expand to:
- Python (FastAPI, Django classes/functions)
- TypeScript (Node.js modules/classes)

### 🚀 **Long-term** (future quarters)
Support Go, Rust, and other systems programming languages for microservices and infrastructure code.

## Statistics

```
Total Tools: 21
├── Read/List: 8
├── Write/Modify: 6
├── Search: 3
├── Extract: 3
│   ├── extract_docstrings (Python, JS, PHP)
│   └── extract_sql_schema (SQL)
└── Info: 1

Languages Supported:
├── Python ✓
├── JavaScript ✓
├── PHP ✓
└── SQL ✓

Code Generation Support:
└── NONE (yet)

Recommended Next Step:
└── Add PHP + JavaScript generation (WordPress standards)
```
