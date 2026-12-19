#!/bin/bash

#The purpose of the bash script is to analyse, monitor and recover various sorts of data from the web.
#The Script shall use N-Map for network analysis and provide customized results the scope of which is yet to be determined
#The Script shall also function on other networking tools such as IPtables and firewalls in order to determine the state of the network. 
#It shall relay information to the user about the forensics and info about various happenings such as your ip etc.

#Four modules are present currently. The IP module and the Reconnaissance module, The Encryptor © and Vulnerous web ©.

#The Encryptor © by Ankush Sharma makes official debut in version 1.2 #######################
#To learn more about the encryptor visit https://github.com/ScorchingShade/Encryptor ######## 

#Vulnerous-web © by Ankush Sharma makes official debut in version 2.5 #######################
#To learn more about the encryptor visit https://github.com/ScorchingShade/Vulnerous-web ######## 


VERSION="3.0"
#### Declare global vars ##########
CURRENT_DIR=`pwd`
###Fetch IP public and private#####
PRIV_IP_ADDR=`hostname -I | awk '{print $1}'`
PUB_IP_ADDR=`wget -qO- https://ipecho.net/plain ; echo`

###COLORS##########################
RED='\033[0;31m'
NC='\033[0m'

####Distribution and terminal detection##########################
# Vulnerous must not assume GNOME. The desktop environment decides
# which terminal emulator is available (gnome-terminal on GNOME,
# konsole on KDE Plasma, xfce4-terminal on XFCE, and so on), and the
# distribution decides which package manager installs prerequisites.
# Detection order in detect_terminal():
#   1. $TERMINAL, when set and executable (bare name or path)
#   2. the terminal matching $DESKTOP_SESSION / $XDG_CURRENT_DESKTOP
#   3. the first known terminal found on $PATH
#   4. nothing, in which case launch_in_terminal() runs the command
#      directly in the current terminal (headless or SSH sessions)

# Print the first candidate from "$@" that is on $PATH, if any.
__first_available_command(){
	local candidate
	for candidate in "$@"; do
		if command -v "$candidate" >/dev/null 2>&1; then
			printf '%s\n' "$candidate"
			return 0
		fi
	done
	return 1
}

# Echo the terminal emulator to use for opening child suites, or
# nothing (exit 1) when no graphical terminal is available.
detect_terminal(){
	local detected=""
	local desktop=""

	# 1. Explicit user choice always wins.
	if [[ -n "${TERMINAL:-}" ]] && command -v "$TERMINAL" >/dev/null 2>&1; then
		printf '%s\n' "$TERMINAL"
		return 0
	fi

	# 2. Prefer the terminal shipped with the current desktop.
	desktop="${DESKTOP_SESSION:-} ${XDG_CURRENT_DESKTOP:-}"
	desktop="${desktop,,}"
	case "$desktop" in
		*kde*|*plasma*)	detected=$(__first_available_command konsole) || true ;;
		*xfce*)		detected=$(__first_available_command xfce4-terminal) || true ;;
		*lxqt*)		detected=$(__first_available_command qterminal lxterminal) || true ;;
		*lxde*)		detected=$(__first_available_command lxterminal) || true ;;
		*mate*)		detected=$(__first_available_command mate-terminal gnome-terminal) || true ;;
		*cinnamon*)	detected=$(__first_available_command gnome-terminal mate-terminal) || true ;;
		*gnome*|*ubuntu*|*pantheon*)
				detected=$(__first_available_command gnome-terminal) || true ;;
	esac
	if [[ -n "$detected" ]]; then
		printf '%s\n' "$detected"
		return 0
	fi

	# 3. Any known terminal, whatever the desktop. x-terminal-emulator
	#    is the Debian alternatives entry for the preferred terminal.
	__first_available_command gnome-terminal konsole xfce4-terminal \
		mate-terminal lxterminal qterminal alacritty kitty wezterm \
		xterm uxterm x-terminal-emulator xdg-terminal
}

# Run "$@" inside the detected terminal emulator, or directly in the
# current terminal when no graphical terminal is available. Each
# terminal has its own syntax for running a command, handled below.
launch_in_terminal(){
	local terminal=""
	terminal=$(detect_terminal) || terminal=""

	if [[ -z "$terminal" ]]; then
		"$@"
		return $?
	fi

	case "${terminal##*/}" in
		gnome-terminal|alacritty|kitty)
			# Modern syntax: command after a -- separator.
			"$terminal" -- "$@" ;;
		wezterm)
			"$terminal" start -- "$@" ;;
		xfce4-terminal|mate-terminal|lxterminal)
			# These take the whole command as one -e string.
			"$terminal" -e "$*" ;;
		xdg-terminal)
			# xdg-terminal takes the command as positional arguments.
			"$terminal" "$@" ;;
		*)
			# konsole, qterminal, xterm, uxterm, x-terminal-emulator
			# and any custom $TERMINAL follow the -e convention.
			"$terminal" -e "$@" ;;
	esac
}

# Echo the distribution ID from /etc/os-release, or "unknown".
detect_distro(){
	local distro="unknown"
	if [[ -r /etc/os-release ]]; then
		local id=""
		id=$(sed -n 's/^ID=//p' /etc/os-release | head -n 1 | tr -d '"')
		if [[ -n "$id" ]]; then
			distro="$id"
		fi
	fi
	printf '%s\n' "$distro"
}

# Echo the first known package manager on $PATH, if any.
detect_package_manager(){
	__first_available_command apt-get dnf yum pacman zypper apk
}

# Warn, with a command that matches the user's distribution, when a
# prerequisite tool is missing. Non-fatal: the suites report their own
# failures if a tool they need is not installed.
check_prerequisites(){
	local missing=""
	local tool
	for tool in nmap bc; do
		# type -P searches $PATH only: command -v would match the
		# nmap() function defined below and miss a missing binary.
		if ! type -P "$tool" >/dev/null 2>&1; then
			missing="$missing $tool"
		fi
	done
	[[ -z "$missing" ]] && return 0

	local pkg_manager=""
	pkg_manager=$(detect_package_manager) || pkg_manager=""
	local hint=""
	case "$pkg_manager" in
		apt-get)	hint="sudo apt-get install$missing" ;;
		dnf)		hint="sudo dnf install$missing" ;;
		yum)		hint="sudo yum install$missing" ;;
		pacman)		hint="sudo pacman -S$missing" ;;
		zypper)		hint="sudo zypper install$missing" ;;
		apk)		hint="sudo apk add$missing" ;;
		*)		hint="install$missing with your distribution package manager" ;;
	esac
	echo "$(tput setab 1)Warning: missing prerequisite(s):$missing $(tput sgr0)"
	echo "Detected distribution: $(detect_distro)${pkg_manager:+ (package manager: $pkg_manager)}"
	echo "To install them, run: $hint"
}

################################progress bar###############################################################
progress_bar()
{
  local DURATION=$1
  local INT=0.25      # refresh interval

  local TIME=0
  local CURLEN=0
  local SECS=0
  local FRACTION=0

  local FB=2588       # full block

  trap "echo -e $(tput cnorm); trap - SIGINT; return" SIGINT

  echo -ne "$(tput civis)\r$(tput el)│"                # clean line

  local START=$( date +%s%N )

  while [ $SECS -lt $DURATION ]; do
    local COLS=$( tput cols )

    # main bar
    local L=$( bc -l <<< "( ( $COLS - 5 ) * $TIME  ) / ($DURATION-$INT)" | awk '{ printf "%f", $0 }' )
    local N=$( bc -l <<< $L                                              | awk '{ printf "%d", $0 }' )

    [ $FRACTION -ne 0 ] && echo -ne "$( tput cub 1 )"  # erase partial block

    if [ $N -gt $CURLEN ]; then
      for i in $( seq 1 $(( N - CURLEN )) ); do
        echo -ne \\u$FB
      done
      CURLEN=$N
    fi

    # partial block adjustment
    FRACTION=$( bc -l <<< "( $L - $N ) * 8" | awk '{ printf "%.0f", $0 }' )

    if [ $FRACTION -ne 0 ]; then 
      local PB=$( printf %x $(( 0x258F - FRACTION + 1 )) )
      echo -ne \\u$PB
    fi

    # percentage progress
    local PROGRESS=$( bc -l <<< "( 100 * $TIME ) / ($DURATION-$INT)" | awk '{ printf "%.0f", $0 }' )
    echo -ne "$( tput sc )"                            # save pos
    echo -ne "\r$( tput cuf $(( COLS - 6 )) )"         # move cur
    echo -ne "│ $PROGRESS%"
    echo -ne "$( tput rc )"                            # restore pos

    TIME=$( bc -l <<< "$TIME + $INT" | awk '{ printf "%f", $0 }' )
    SECS=$( bc -l <<<  $TIME         | awk '{ printf "%d", $0 }' )

    # take into account loop execution time
    local END=$( date +%s%N )
    local DELTA=$( bc -l <<< "$INT - ( $END - $START )/1000000000" \
                   | awk '{ if ( $0 > 0 ) printf "%f", $0; else print "0" }' )
    sleep $DELTA
    START=$( date +%s%N )
  done

  echo $(tput cnorm)
  trap - SIGINT
}
###############################################################################################################################
logo(){
	echo "$(tput setaf 1)                                                  
              (                                   
 (   (    (   )\          (   (           (       
 )\  )\  ))\ ((_) (      ))\  )(    (    ))\  (   
((_)((_)/((_) _   )\ )  /((_)(()\   )\  /((_) )\  
\ \ / /(_))( | | _(_/( (_))   ((_) ((_)(_))( ((_) 
 \ V / | || || || ' \))/ -_) | '_|/ _ \| || |(_-< 
  \_/   \_,_||_||_||_| \___| |_|  \___/ \_,_|/__/
  
  $(tput sgr0)"
}

function __init__(){
	echo "$(tput setab 6)Initialising programme$(tput sgr0)"
	progress_bar 2
	echo "$(tput sgr 6)Finished Initialisation$(tput sgr0)"
	#statements
	#printf "\n# # # # # # # # # # # # # # Welcome to the Vulnerous # # # # # # # # # # # # # #\n"
	logo
	printf "\nWith Vulnerous you can perform easy analysis of network, calculate network details and statistics and create detailed reports.\nThe tool helps beginners to create modular VA reports and use several toolkits in an ethical hacker's arsenal.\n"
	check_prerequisites

}

####Ip info######
function find_ip(){

	echo "$(tput setab 4)Your Private IP is: $PRIV_IP_ADDR$(tput sgr0)"
	echo "$(tput setab 5)Your Public IP is: $PUB_IP_ADDR$(tput sgr0)"
	echo "$(tput setab 1)Exiting IP Suite...$(tput sgr0)"
}

### Adding the Encryptor Module support #####
### The Encryptor ©  is a software by Ankush Sharma ##
### Please read the license before its usage #######
function Encryptor(){
	launch_in_terminal python3 "$CURRENT_DIR/Source.py"

}

### Adding Vulnerous-web Module support #####
### Vulnerous-web © is a software by Ankush Sharma ##
### Please read the license before its usage #######
function Vulnerous-web(){
	printf "$(tput setab 3)\nINFO--- by default, your localhost will be analysed at 127.0.0.1\n $(tput sgr0)"
	printf "\n$(tput setab 2)Enter the website you want to analyse by Vulnerous-web© (avoid writing htts:// or www etc):$(tput sgr0)\n"
	read URL
	if [[ -z "$URL"  ]]; then
				#statements
				echo "$(tput setab 1)Empty URL, analysing localhost now...$(tput sgr0)"
				launch_in_terminal python3 "$CURRENT_DIR/Vulweb.py" 127.0.0.1
			else
				echo "$(tput setab 2)Analysing $URL now .....$(tput sgr0)"
				launch_in_terminal python3 "$CURRENT_DIR/Vulweb.py" "$URL"
			fi
	

}


function nmap(){

	echo "$(tput setaf 6)                                                                                                                            
 _ _ _     _                      _          _____                         _                            _____     _ _       
| | | |___| |___ ___ _____ ___   | |_ ___   | __  |___ ___ ___ ___ ___ ___|_|___ ___ ___ ___ ___ ___   |   __|_ _|_| |_ ___ 
| | | | -_| |  _| . |     | -_|  |  _| . |  |    -| -_|  _| . |   |   | .'| |_ -|_ -| .'|   |  _| -_|  |__   | | | |  _| -_|
|_____|___|_|___|___|_|_|_|___|  |_| |___|  |__|__|___|___|___|_|_|_|_|__,|_|___|___|__,|_|_|___|___|  |_____|___|_|_| |___|
                                                                                                                             $(tput sgr0)"


	###Target analysis##
	re='[0-9./]'
	TARGET='127.0.0.1'
	truth_Check=1

	while [[ truth_Check ]]; do
	
		#statements
			echo "$(tput setab 6)Enter the target IP address: (e.g 192.168.1.1)$(tput sgr0) "
			read TARGET
			if [[ "$TARGET" =~ $re  ]]; then
				#statements
				echo "$(tput setab 2)Target accepted.$(tput sgr0)"
				break
			else
				echo "$(tput setab 1)Wrong Target info! $(tput sgr0)"			
			fi

	done

while [[ 1 ]]; do
		#statements
	

	printf "$(tput setab 4)What do you want to know? Chose the option below:\n1) Discover hosts connected.\n2) Discover MAC address, scripts etc.\n3) Calculate the ip subnets and other info.\n4) Find/guess target OS.\n5) Exit reconnaissance suite!\n$(tput sgr0)"
	read option

	case $option in
		1 ) echo "$(tput setab 3)Please wait while the report is generated...$(tput sgr0)"
			`sudo nmap -F $TARGET >> Discovery_report.txt`
			echo "$(tput setab 2)The report has been generated in `pwd`/Discovery_report.txt$(tput sgr0)"
			;;		
		
		2 ) echo "$(tput setab 3)Please wait while the report is generated...$(tput sgr0)"
			`sudo nmap -sC $TARGET >> Script_report.txt`
			echo "$(tput setab 2)The report has been generated in `pwd`/Script_report.txt $(tput sgr0)"
			;;

		3 ) echo "$(tput setab 3)Please wait while the report is generated...$(tput sgr0)"
			Calculation= `sudo ipcalc $TARGET >> Calculation_report.txt`
			echo "$(tput setab 2)The report has been generated in `pwd`/Calculation_report.txt$(tput sgr0)"
			
			;;

		4 ) echo "$(tput setab 3)Performing a stealth OS scan,the packets won't be detected, please wait while the report is generated...$(tput sgr0)"
			`sudo nmap -v -Pn -O $TARGET >> OS_report.txt`
			echo "$(tput setab 2)The report has been generated in `pwd`/OS_report.txt$(tput sgr0)"
			echo "$(tput setab 6)The os is guessed at the parameter OS details$(tput sgr0)"
			;;

		5 ) echo "Exiting reconnaissance suite...."
			break
			;;		

	esac
	done

	echo "Placeholder"
	
}

# Only run the interactive menu when executed directly, so the
# functions above can be sourced (and tested) by other scripts.
if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then

__init__

while [[ 1 ]]; do
	
	printf "\nPlease chose your suite below:\n1) IP Finder suite\n2) Reconnaissance Suite.\n3) Encryptor ©  by Ankush\n4) Vulnerous-web ©  by Ankush\n5) Exit Vulnerous.\n"
	read option

	case $option in
		1 ) echo "$(tput setab 2)Loading IP finder.$(tput sgr0)"
			progress_bar 1
			find_ip
			;;
		2 ) echo "$(tput setab 2)Loading Reconnaissance Suite.$(tput sgr0)"
			progress_bar 2
			nmap
			;;

		3 ) echo "$(tput setab 2)Loading Encryptor ©  by Ankush$(tput sgr0)"
			Encryptor
			;;
		4 ) echo "$(tput setab 2)Loading Vulnerous-web© by Ankush$(tput sgr0)"
			Vulnerous-web
			printf "\n$(tput setab 1)Your vulnerability reports will be generated and saved in your current directory! Please refer to Vulnerous-Vulnerability-Report to check for all the vulnerabilities found on the given url.$(tput sgr0)\n\n"
			;;	
		5 ) echo "$(tput setab 1)Are you sure you want to exit Vulnerous? (y/n)$(tput sgr0)"
			read choice

			if [ "$choice" = "y" ] || [ "$choice" = "Y" ] || [ "$choice" = "yes" ] || [ "$choice" = "YES" ] || [ "$choice" = "Yes" ];then
				printf "\nThank you for using Vulnerous, authored by Ankush Sharma. A product of AINC, Creating Code"
				exit -1
			else
				continue	
			fi	
			;;	

		esac



	done

fi




