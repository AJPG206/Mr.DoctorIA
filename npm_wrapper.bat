REM Simple npm wrapper with PATH guarantee
@echo off
set PATH=C:\Program Files\nodejs;%PATH%
call npm.cmd %*
