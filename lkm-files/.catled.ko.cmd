cmd_/home/pi/cat-cam/catled.ko := ld -r  -EL  --build-id=sha1  -T scripts/module.lds -o /home/pi/cat-cam/catled.ko /home/pi/cat-cam/catled.o /home/pi/cat-cam/catled.mod.o;  true
