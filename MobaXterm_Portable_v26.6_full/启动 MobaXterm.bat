@echo off
setlocal enabledelayedexpansion
rem ==========================================================================
rem  MobaXterm 26.6 简体中文版 - 一键启动
rem
rem  双击本文件即可完成下面的全部操作，不需要手动导入注册表或改设置：
rem    1) 关闭正在运行的 MobaXterm
rem    2) 给资源管理器右键菜单写入中文标签（只改已存在菜单项的显示文字）
rem    3) 用终端菜单钩子 MobaXterm_zh-CN.exe 启动主程序
rem       （终端窗口的右键菜单文字由它在菜单弹出时替换，不改任何命令）
rem    4) 等 MobaXterm 把原版 MoTTY / MobaRTE 解压到临时目录后，用本目录的中文版替换：
rem       %TEMP%\Mxt266\mx86_64b\bin\MoTTY.exe   <- MoTTY_zh.exe
rem       %TEMP%\Mxt266\mx86_64b\bin\MobaRTE.exe <- MobaRTE_zh.exe（MobaTextEditor / MobaDiff 等办公工具）
rem       两个文件都替换成功并再确认几次一致后，后台窗口自动关闭（最多等 120 秒）
rem
rem  本脚本只用本目录内的文件，不联网、不改系统文件。
rem ==========================================================================
cd /d "%~dp0"

set "MAIN=MobaXterm_Personal_26.6_zh_exefile.exe"
set "HOOK=MobaXterm_zh-CN.exe"
set "PATCH=MoTTY_zh.exe"
set "TARGET=%TEMP%\Mxt266\mx86_64b\bin\MoTTY.exe"
set "PATCH2=MobaRTE_zh.exe"
set "TARGET2=%TEMP%\Mxt266\mx86_64b\bin\MobaRTE.exe"

if /i "%~1"=="watch" goto :WATCH

if not exist "%MAIN%"  ( echo 缺少 %MAIN% & pause & exit /b 1 )
if not exist "%HOOK%"  ( echo 缺少 %HOOK% & pause & exit /b 1 )
if not exist "%PATCH%" ( echo 缺少 %PATCH% & pause & exit /b 1 )
if not exist "%PATCH2%" ( echo 缺少 %PATCH2% & pause & exit /b 1 )

rem ---------- 1) 关闭正在运行的 MobaXterm（含终端子进程） ----------
taskkill /IM "%MAIN%" /F >nul 2>&1
taskkill /IM "%HOOK%" /F >nul 2>&1
taskkill /IM "MoTTY.exe" /F >nul 2>&1
taskkill /IM "XWin_MobaX.exe" /F >nul 2>&1
ping -n 2 127.0.0.1 >nul

rem ---------- 2) 资源管理器右键菜单的中文标签 ----------
rem 只对已存在的菜单项改默认值(显示名)，不新建键，不动 command / icon
call :SetLabel "HKCU\Software\Classes\Directory\shell\OpenWithMobaXterm" "在此打开 MobaXterm 终端"
call :SetLabel "HKCU\Software\Classes\Directory\Background\shell\OpenWithMobaXterm" "在此打开 MobaXterm 终端"
call :SetLabel "HKCU\Software\Classes\Drive\shell\OpenWithMobaXterm" "在此打开 MobaXterm 终端"
call :SetLabel "HKCU\Software\Classes\*\shell\MobaTextEditor" "用 MobaTextEditor 编辑"
call :SetLabel "HKCU\Software\Classes\Directory\shell\MobaDiff" "用 MobaDiff 比较"
call :SetLabel "HKCU\Software\Classes\Directory\shell\OpenWithMobaFind" "用 MobaFind 查找文本"
call :SetLabel "HKCU\Software\Classes\Directory\Background\shell\OpenWithMobaFind" "用 MobaFind 查找文本"
call :SetLabel "HKCU\Software\Classes\Drive\shell\OpenWithMobaFind" "用 MobaFind 查找文本"

rem ---------- 3) 通过终端菜单钩子启动主程序 ----------
start "" "%HOOK%" --exe "%MAIN%"

rem ---------- 4) 后台替换被 MobaXterm 解压出来的原版 MoTTY / MobaRTE ----------
start "" /min cmd /c ""%~f0" watch"
exit /b 0

:SetLabel
reg query "%~1" >nul 2>&1 || exit /b 0
reg add "%~1" /ve /d "%~2" /f >nul 2>&1
exit /b 0

:WATCH
rem 每 1 秒看一次：临时目录里的原版 MoTTY / MobaRTE 与本目录中文版不一致就覆盖
rem 两个文件都存在且一致、连续确认 3 次即认为完成，窗口自动关闭；最多等 120 秒
title MobaXterm 汉化守护
set "ok=0"
set "n=0"
:LOOP
set "allok=1"
call :Sync "%PATCH%" "%TARGET%"
call :Sync "%PATCH2%" "%TARGET2%"
if "!allok!"=="1" ( set /a ok+=1 ) else ( set "ok=0" )
if !ok! geq 3 goto :END
set /a n+=1
if !n! geq 120 goto :END
ping -n 2 127.0.0.1 >nul
goto :LOOP
:END
exit /b 0

:Sync
rem %1=本目录中文版文件  %2=临时目录里的目标文件
rem 目标不存在或内容不同就等待/覆盖（allok=0）；一致则保持 allok=1
if not exist "%~2" ( set "allok=0" & exit /b 0 )
fc /b "%~1" "%~2" >nul 2>&1
if errorlevel 1 (
  copy /y "%~1" "%~2" >nul 2>&1
  set "allok=0"
)
exit /b 0
