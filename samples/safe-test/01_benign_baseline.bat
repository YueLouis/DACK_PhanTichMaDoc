@echo off
setlocal

set "OUT=%TEMP%\anma_group05_benign_baseline.txt"

echo ANMA Group05 benign baseline test > "%OUT%"
echo Timestamp: %DATE% %TIME% >> "%OUT%"
echo Computer: %COMPUTERNAME% >> "%OUT%"
echo User: %USERNAME% >> "%OUT%"

echo Created benign test log:
echo %OUT%

endlocal
