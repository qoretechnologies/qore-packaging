
	
if [ -x /usr/lib/systemd/systemd-update-helper ]; then				
	/usr/lib/systemd/systemd-update-helper mark-install-system-units slapd.service || : 
fi
