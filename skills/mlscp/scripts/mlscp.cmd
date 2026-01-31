@echo off
REM MLSCP CLI helper for Windows
REM https://github.com/sirkrouph-dev/mlcp

setlocal enabledelayedexpansion

set "SCRIPT_DIR=%~dp0"
set "SKILL_DIR=%SCRIPT_DIR%.."

if "%1"=="" goto :help
if "%1"=="help" goto :help
if "%1"=="--help" goto :help
if "%1"=="-h" goto :help

if "%1"=="parse" goto :parse
if "%1"=="validate" goto :validate
if "%1"=="vocab" goto :vocab

echo Unknown command: %1
echo Run 'mlscp.cmd help' for usage
exit /b 1

:parse
shift
set "CMD=%*"
python -c "from mlscp import parse; import json; cmd = parse(r'''%CMD%'''); print(json.dumps({'operation': cmd.operation.name, 'target': cmd.target}, indent=2))"
goto :eof

:validate
shift
set "CMD=%*"
python -c "from mlscp import parse; cmd = parse(r'''%CMD%'''); print('Valid MLSCP command'); print(f'  Operation: {cmd.operation.name}'); print(f'  Target: {cmd.target}')"
if errorlevel 1 (
    echo Invalid command
)
goto :eof

:vocab
if "%2"=="init" (
    set "PROJECT_PATH=%3"
    if "%PROJECT_PATH%"=="" set "PROJECT_PATH=."
    python -c "from mlscp.core.vocabulary import VocabularyGenerator; g = VocabularyGenerator('%PROJECT_PATH%'); g.generate_vocabulary(['.py']); g.save_vocabulary(); print(f'Created vocabulary with {len(g.vocabulary)} mappings')"
    goto :eof
)
if "%2"=="list" (
    if exist .mlscp_vocab.json (
        type .mlscp_vocab.json
    ) else (
        echo No vocabulary file found. Run: mlscp.cmd vocab init
    )
    goto :eof
)
echo Usage: mlscp.cmd vocab ^<init^|list^> [path]
goto :eof

:help
echo MLSCP CLI - Micro LLM Swarm Communication Protocol
echo.
echo Usage: mlscp.cmd ^<command^> [arguments]
echo.
echo Commands:
echo   parse ^<command^>       Parse an MLSCP command
echo   validate ^<command^>    Check command syntax
echo   vocab init [path]     Generate vocabulary
echo   vocab list            List vocabulary mappings
echo   help                  Show this help
echo.
echo Examples:
echo   mlscp.cmd parse "F+ s/app ^> ln47 + 'code'"
echo   mlscp.cmd vocab init .
echo.
echo Documentation: https://github.com/sirkrouph-dev/mlcp
goto :eof
