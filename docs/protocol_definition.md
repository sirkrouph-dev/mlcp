
# MLSCP v0.1 — Micro LLM Swarm Communication Protocol
**A Token-Efficient, Deterministic Command Language for Specialist Model Swarms**

*Purpose: Enable robust, unambiguous, and highly efficient agent-to-agent communication for micro-LLM swarms (≤1B params) where every token counts and runtime ambiguity is unacceptable.*

---

## Why MLSCP?

Modern LLM-based agent swarms need a protocol that:
- **Minimizes token usage** (for small context windows)
- **Eliminates ambiguity** (no LLM guesswork at runtime)
- **Enables deterministic routing** (specialist model swapping)
- **Is fully parseable by regex/BNF, not LLMs**

MLSCP is designed to be the TCP/IP of micro-LLM swarms: lean, deterministic, and ruthlessly efficient.

## 🎯 Core Philosophy

**"If the protocol needs an LLM to understand itself, it has failed."**

MLSCP v0.1 is designed for micro-LLM swarms where:
- **Token efficiency is critical** (small context windows: 2K–32K)
- **Commands must be unambiguous by construction** 
- **Specialist models are swapped** based on explicit command type
- **All "intelligence" is baked into structure** — no runtime LLM parsing

## 🏗️ Architecture Overview

```
Agent Request → [Vocab Expander] → MLSCP Parser → Specialist Router → Target Agent → Structured Response
       ↑                                                                        ↓
  (CLI/Editor UX)                                                       (Schema Validator → Error Code)
```

**Removed Complexity:**
- ❌ Runtime LLM ambiguity resolution
- ❌ LLM-based error handling  
- ❌ Dynamic vocabulary learning
- ❌ Context handoff between specialists

**Added Determinism:**
- ✅ Git-like vocabulary hashing (collision-free)
- ✅ Schema-based response validation
- ✅ Explicit context passing in commands
- ✅ Unified grammar specification

## 📚 Vocabulary Layer — Human-Readable Truncation

### Phase 1: Simple Truncation (Human-Readable) with Directory Support
```python
def generate_mlscp_id(filepath: str, existing_abbrevs: set = None) -> str:
    """
    Human-readable abbreviations with directory prefixes (Python-only, no .py extension)
    
    Files:
    src/chain_orchestrator.py → s/co
    utils/file_manager.py → u/fm  
    models/binary_tree.py → m/bt
    src/app/backend/reader_formatter.py → sab/rf
    
    Directories:
    src/utils/helpers/ → suh/
    config/database/migrations/ → cdm/
    tests/integration/api/ → tia/
    """
    # Handle directories (ending with /)
    if filepath.endswith('/'):
        return abbreviate_directory(filepath, existing_abbrevs)
    
    # Handle files - extract directory and filename
    path_parts = filepath.split('/')
    filename = path_parts[-1]
    directories = path_parts[:-1]
    
    # Remove .py extension since we're Python-only
    name = filename.replace('.py', '')
    
    # Generate directory prefix
    if directories:
        # For nested paths like src/app/backend → sab
        dir_prefix = ''.join(d[0] for d in directories if d)
        if len(dir_prefix) > 4:  # If too long, use intelligent truncation
            dir_prefix = directories[0][0] + directories[-1][0] + directories[-2][0] if len(directories) > 2 else dir_prefix[:4]
    else:
        dir_prefix = ""
    
    # Generate filename abbreviation
    parts = name.split('_')
    if len(parts) == 1:
        # Single word - take first 2 chars for readability
        if len(name) <= 4:
            base = name
        else:
            base = name[:2] 
    else:
        # Multiple parts - take first letter of each part (max 3)
        base = ''.join(part[0] for part in parts[:3] if part)
    
    # Combine with directory prefix
    if dir_prefix:
        abbrev = f"{dir_prefix}/{base}"
    else:
        abbrev = base
    
    # Handle collisions by extending with numbers
    if existing_abbrevs:
        counter = 1
        original_abbrev = abbrev
        while abbrev in existing_abbrevs:
            if '/' in original_abbrev:
                prefix, suffix = original_abbrev.split('/', 1)
                abbrev = f"{prefix}/{suffix}{counter}"
            else:
                abbrev = f"{original_abbrev}{counter}"
            counter += 1
    
    return abbrev

def abbreviate_directory(dirpath: str, existing_abbrevs: set = None) -> str:
    """
    Abbreviate directory paths by taking first letter of each level
    
    src/utils/helpers/ → suh/
    config/database/migrations/ → cdm/
    tests/integration/api/v2/ → tiav/
    """
    # Remove trailing slash and split path
    path_parts = dirpath.rstrip('/').split('/')
    
    # Take first letter of each directory level
    abbrev_parts = []
    for part in path_parts:
        if part:  # Skip empty parts
            # For directory names with underscores, take first letter of each word
            if '_' in part:
                words = part.split('_')
                abbrev_parts.append(''.join(w[0] for w in words if w))
            else:
                abbrev_parts.append(part[0])
    
    base_abbrev = ''.join(abbrev_parts) + '/'
    
    # Handle collisions by extending with numbers
    if existing_abbrevs:
        counter = 1
        original_base = base_abbrev[:-1]  # Remove trailing slash for counter
        abbrev = base_abbrev
        while abbrev in existing_abbrevs:
            abbrev = f"{original_base}{counter}/"
            counter += 1
        return abbrev
    
    return base_abbrev

# Examples:
# Files with directory prefixes:
# src/chain_orchestrator.py → s/co
# utils/file_manager.py → u/fm
# models/binary_tree.py → m/bt
# src/app/backend/reader_formatter.py → sab/rf
# tests/integration/api/endpoints.py → tia/ep
# services/auth/authentication_service.py → sa/as

# Directories:
# src/utils/helpers/ → suh/
# config/database/migrations/ → cdm/
# tests/integration/api/ → tia/
# src/components/auth_system/ → scas/
```

### Phase 2: Collision Resolution (Simple Extension)
```python
def build_vocabulary(file_paths: list) -> dict:
    """Build complete vocabulary with collision resolution"""
    vocab_map = {}
    reverse_map = {}
    existing_abbrevs = set()
    
    for path in file_paths:
        abbrev = generate_mlscp_id(path, existing_abbrevs)
        vocab_map[path] = abbrev
        reverse_map[abbrev] = path
        existing_abbrevs.add(abbrev)
    
    return vocab_map, reverse_map
```

### Vocabulary Storage
```json
// mlscp_vocab.json (generated at project init)
{
  "vocabulary": {
    "src/chain_orchestrator.py": "s/co",
    "utils/file_manager.py": "u/fm",
    "models/binary_tree.py": "m/bt",
    "services/auth_service.py": "s/as",
    "handlers/error_handler.py": "h/eh",
    "src/app/backend/reader_formatter.py": "sab/rf",
    "tests/integration/api/endpoints.py": "tia/ep",
    "config/database/migrations/": "cdm/",
    "src/utils/helpers/": "suh/"
  },
  "reverse_lookup": {
    "s/co": "src/chain_orchestrator.py",
    "u/fm": "utils/file_manager.py", 
    "m/bt": "models/binary_tree.py",
    "s/as": "services/auth_service.py",
    "h/eh": "handlers/error_handler.py",
    "sab/rf": "src/app/backend/reader_formatter.py",
    "tia/ep": "tests/integration/api/endpoints.py",
    "cdm/": "config/database/migrations/",
    "suh/": "src/utils/helpers/"
  },
  "version": "1.0",
  "project_root": "e:/Development/MyProject"
}
```


## 🔤 Unified Grammar Specification (ABNF/BNF)

```bnf
<mlscp_command> ::= <operation> <target> <action> <context_block>

<operation>     ::= "F+" | "F~" | "F-" | "F?" |     // File ops
                    "D+" | "D~" | "D-" | "D?" |     // Directory ops  
                    "V+" | "V~" | "V-" | "V?" |     // Variable ops  
                    "L+" | "L~" | "L-" | "L?" |     // Logic ops
                    "M+" | "M~" | "M-" | "M?"       // Macro ops

<target>        ::= <file_id> | <dir_id> | <var_id> | <func_id>
<file_id>       ::= <dir_prefix>"/"<file_abbrev> | <file_abbrev>  // e.g., s/co, u/fm, m/bt
<dir_id>        ::= <dir_abbrev>"/"                              // e.g., suh/, cdm/, tia/
<dir_prefix>    ::= [a-z]{1,4}                                   // s, u, m, sab, tia
<file_abbrev>   ::= [a-z]{1,3}                                   // co, fm, bt, rf
<dir_abbrev>    ::= [a-z]{2,6}                                   // suh, cdm, tia, scas
<var_id>        ::= "v_" [a-zA-Z_][a-zA-Z0-9_]*                 // e.g., v_max_retries
<func_id>       ::= "fn_" [a-zA-Z_][a-zA-Z0-9_]*                // e.g., fn_process_task

<action>        ::= ">" <location> <operation_detail>
<location>      ::= "ln" <line_num> | "fn:" <function_name> | "cls:" <class_name> | "all"
<operation_detail> ::= "+" <content> | "~" <old> "→" <new> | "-" <range>

<context_block> ::= "CTX{" <context_json> "}"
<context_json>  ::= JSON object with project state
```


## 🤖 Command Examples

### File Operations
```bash
# Add retry logic at specific line
F+ s/co > ln47 + "if retry > 3: break" CTX{"prev":"task_queue","intent":"retry_logic"}

# Modify function signature
F~ u/fm > fn:copy_file ~ "def copy_file(src, dst)" → "def copy_file(src, dst, progress_callback=None)" CTX{"intent":"add_progress"}

# Remove code block  
F- m/bt > ln30-35 CTX{"reason":"deprecated_method"}

# Query file imports
F? s/co > imports CTX{"need":"dependency_analysis"}

# Work with nested files
F+ sab/rf > ln20 + "def format_data(self, data):" CTX{"intent":"add_formatter"}
F~ tia/ep > fn:get_user ~ "async def get_user(id)" → "async def get_user(id, include_permissions=False)" CTX{"api":"v2_upgrade"}
```

### Directory Operations
```bash
# Create new directory structure
D+ suh/ > all + "validators/" CTX{"intent":"organize_utilities"}

# Move files between directories  
D~ mds/ > all ~ "binary_tree.py" → "trees/binary_tree.py" CTX{"refactor":"categorize_structures"}

# Remove empty directory
D- old/ > all CTX{"reason":"cleanup_unused"}

# Query directory contents
D? tia/ > all CTX{"need":"test_inventory"}
```

### Variable Operations
```bash
# Add new variable with default
V+ v_max_retries int default=5 CTX{"scope":"global","purpose":"retry_limit"}

# Rename variable
V~ v_old_count → v_retry_count CTX{"refactor":"naming_consistency"}

# Remove deprecated variable
V- v_deprecated_var CTX{"reason":"unused_after_refactor"}
```

### Logic Operations  
```bash
# Add conditional logic
L+ "if task.failed: task.retry()" CTX{"pattern":"error_handling"}

# Transform loop structure
L~ "for item in items" → "while condition and items" CTX{"optimization":"early_exit"}

# Remove try-catch block
L- try_block CTX{"reason":"handled_upstream"}
```

## 🔄 Specialist Routing System

### Deterministic Command Mapping
```python
SPECIALIST_ROUTING = {
    # File operations → File Editor Specialist
    "F+": "models/file_editor_0.6b.pt",
    "F~": "models/file_editor_0.6b.pt", 
    "F-": "models/file_editor_0.6b.pt",
    "F?": "models/file_query_0.6b.pt",
    
    # Directory operations → Directory Manager Specialist
    "D+": "models/directory_manager_0.6b.pt",
    "D~": "models/directory_manager_0.6b.pt",
    "D-": "models/directory_manager_0.6b.pt", 
    "D?": "models/directory_query_0.6b.pt",
    
    # Variable operations → Variable Manager Specialist  
    "V+": "models/variable_manager_0.6b.pt",
    "V~": "models/variable_manager_0.6b.pt",
    "V-": "models/variable_manager_0.6b.pt",
    "V?": "models/variable_manager_0.6b.pt",
    
    # Logic operations → Logic Specialist
    "L+": "models/logic_injector_0.6b.pt",
    "L~": "models/logic_transformer_0.6b.pt", 
    "L-": "models/logic_remover_0.6b.pt",
    "L?": "models/logic_analyzer_0.6b.pt",
    
    # Fallback
    "default": "models/general_0.6b.pt"
}

def route_to_specialist(command: str) -> str:
    """Deterministic routing based on command prefix"""
    cmd_type = command.split()[0]
    return SPECIALIST_ROUTING.get(cmd_type, SPECIALIST_ROUTING["default"])
```

### Weight Swapping Protocol
```python
class MLSCPSwarmController:
    def __init__(self):
        self.current_model = None
        self.model_cache = {}  # Keep hot models in memory
        
    def execute_command(self, mlscp_command: str) -> dict:
        # 1. Parse command to determine specialist
        specialist_path = route_to_specialist(mlscp_command)
        
        # 2. Swap model if needed (cold start < 500ms target)
        if self.current_model != specialist_path:
            self.swap_model(specialist_path)
            
        # 3. Execute with context
        result = self.current_model.process(mlscp_command)
        
        # 4. Validate response schema
        return self.validate_response(result)
        
    def swap_model(self, model_path: str):
        """Fast model swapping for specialists"""
        if model_path in self.model_cache:
            self.current_model = self.model_cache[model_path]
        else:
            # Load from disk (optimize for SSD/NVMe)
            self.current_model = load_model(model_path)
            if len(self.model_cache) < 3:  # Keep 3 hot
                self.model_cache[model_path] = self.current_model
```


## 🛑 Error Codes & Handling

MLSCP is designed for deterministic, machine-parseable error handling. All errors are returned as structured JSON with explicit error codes, not natural language.

**Common Error Codes:**

| Error Code              | Meaning                                 | Example Fix/Suggestion                |
|------------------------|-----------------------------------------|---------------------------------------|
| TARGET_NOT_FOUND       | Abbreviation or file/var not in vocab   | Suggest closest match                 |
| INVALID_SYNTAX         | Command does not match grammar          | Show expected format                  |
| INVALID_CONTEXT        | CTX block is not valid JSON             | Suggest correct JSON structure        |
| PAYLOAD_ENCODING_ERROR | Payload contains invalid encoding       | Suggest base64 or correct quoting     |
| COLLISION_DETECTED     | Abbreviation collision in vocab         | Suggest alternate abbreviation        |
| SCHEMA_VALIDATION_FAIL | Response does not match schema          | Show schema diff                      |
| UNKNOWN_COMMAND_TYPE   | Command type not recognized             | Suggest valid operation types         |

**Error Example:**
```json
{
    "error": "TARGET_NOT_FOUND",
    "suggestions": ["u/fm", "u/fmt"],
    "fix": "F+ u/fm > ln47 + 'retry logic'"
}
```

### Strict JSON Schema Per Command Type
```python
RESPONSE_SCHEMAS = {
    "F+": {
        "type": "object",
        "required": ["status", "file", "lines_added", "new_hash"],
        "properties": {
            "status": {"enum": ["success", "error"]},
            "file": {"type": "string"},
            "lines_added": {"type": "integer", "minimum": 0},
            "new_hash": {"type": "string", "pattern": "^[a-f0-9]{8}$"},
            "error_code": {"type": "string"}  # Optional
        }
    },
    "V+": {
        "type": "object", 
        "required": ["status", "variable", "type", "scope"],
        "properties": {
            "status": {"enum": ["success", "error"]},
            "variable": {"type": "string"},
            "type": {"type": "string"},
            "scope": {"enum": ["global", "local", "class"]},
            "error_code": {"type": "string"}
        }
    }
    # ... more schemas for each operation type
}

def validate_response(response: dict, command_type: str) -> dict:
    """Zero-LLM validation using jsonschema"""
    import jsonschema
    
    schema = RESPONSE_SCHEMAS.get(command_type)
    if not schema:
        return {"status": "error", "error_code": "UNKNOWN_COMMAND_TYPE"}
        
    try:
        jsonschema.validate(response, schema)
        return response
    except jsonschema.ValidationError as e:
        return {"status": "error", "error_code": "INVALID_RESPONSE_SCHEMA", "details": str(e)}
```


## � How to Contribute or Extend

1. **Extend the ABNF**: To add new operations or payload types, update the ABNF and regenerate the parser/validator.
2. **Add new specialists**: Add to the routing table and provide a schema for new command types.
3. **Improve vocabulary**: Enhance the generator for new file types or languages.
4. **Test rigorously**: Add positive/negative/stress tests for all new grammar or routing changes.

---

### Phase 1: Foundation (MVP — 2 Weeks)
- [x] Protocol definition (this document)
- [ ] Hash-based vocabulary generator (`mlscp_vocab.py`)
- [ ] Static vocabulary storage (`mlscp_vocab.json`)  
- [ ] Command parser with BNF grammar (`mlscp_parser.py`)
- [ ] File operation commands (F+, F~, F-, F?)
- [ ] Specialist router (`mlscp_router.py`)
- [ ] Schema-based response validator (`mlscp_validator.py`)

### Phase 2: Swarm Integration (Post-MVP)
- [ ] Model weight swapping controller
- [ ] Context management system
- [ ] Performance benchmarking (token savings vs accuracy)
- [ ] CLI tool: `mlscp init`, `mlscp vocab`, `mlscp execute`

### Phase 3: Intelligence Layer 
- [ ] Macro system: `M+ init_retry → [F+ ..., V+ ..., L+ ...]`
- [ ] Usage pattern analysis (offline)
- [ ] Command optimization suggestions
- [ ] Chain recipe generation

## 📊 Success Metrics

| Metric | Target | Measurement |
|--------|---------|-------------|
| **Token Efficiency** | 70-80% reduction vs natural language | Input token count comparison |
| **Zero Runtime LLM** | No LLM calls in execution loop | Architecture guarantee |
| **Model Swap Speed** | < 500ms cold start | Benchmark on target hardware |
| **Error Rate** | < 5% command failures | Schema validation + logging |
| **Collision Rate** | < 0.1% vocab collisions | Hash collision analysis |

## 🤔 Critical Research Questions

1. **What's the minimal command grammar that 0.6B models can parse without fine-tuning?**
2. **How much context can we pass explicitly before hitting token limits?**
3. **What's the real-world cold-start time for swapping 0.6B models?**
4. **Can we compress vocab lookup into the model prompt without exceeding context?**
5. **What command patterns emerge in actual swarm workflows?**

## 💡 Key Innovations

### 1. **Git-Like Vocabulary System**
- **Collision-free** by design using stable hashing
- **Human-readable** with semantic prefixes
- **Globally consistent** across all agents in swarm

### 2. **Zero-Runtime-LLM Architecture** 
- **Deterministic parsing** with formal grammar
- **Schema-based validation** instead of LLM interpretation
- **Explicit error codes** rather than natural language errors

### 3. **Specialist Weight Swapping**
- **Command-based routing** to optimal specialist model
- **Hot model caching** for frequently used specialists  
- **Sub-500ms swap targets** for responsive interaction

### 4. **Context-Explicit Commands**
- **No implicit state** between agent interactions
- **Structured context blocks** with project/intent information
- **Stateless specialist execution** for reliable behavior

---


---

*MLSCP is the TCP/IP of micro-LLM swarms — lean, deterministic, and ruthlessly efficient.*


**Next Steps**: Implement the vocabulary generator and command parser to validate the core architecture with real code examples.
