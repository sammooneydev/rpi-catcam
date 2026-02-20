cmd_/home/pi/cat-cam/modules.order := {   echo /home/pi/cat-cam/catled.ko; :; } | awk '!x[$$0]++' - > /home/pi/cat-cam/modules.order
