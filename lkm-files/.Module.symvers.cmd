cmd_/home/pi/cat-cam/Module.symvers := sed 's/ko$$/o/' /home/pi/cat-cam/modules.order | scripts/mod/modpost -m -a   -o /home/pi/cat-cam/Module.symvers -e -i Module.symvers   -T -
