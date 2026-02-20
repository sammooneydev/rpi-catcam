#include <linux/module.h>
#include <linux/kernel.h>
#include <linux/fs.h>
#include <linux/uaccess.h>
#include <linux/gpio.h>

#define DEVICE_NAME "catled"
#define CLASS_NAME  "cat"

//gpio pin numbers for each led used in the project
#define RED_LED   16
#define GREEN_LED 20

static int major_number;
static char msg;

/*
 * called whenever data is written to dev/catled
 * expects a single character (1 or 0)
 */
static ssize_t dev_write(struct file *file, const char __user *buffer,
                         size_t len, loff_t *offset)
{
    if (copy_from_user(&msg, buffer, 1))
        return -EFAULT;

    if (msg == '1') {
        gpio_set_value(GREEN_LED, 1);
        gpio_set_value(RED_LED, 0);
    } else {
        gpio_set_value(GREEN_LED, 0);
        gpio_set_value(RED_LED, 1);
    }

    return len;
}

//file operations supported by this device
static struct file_operations fops = {
    .write = dev_write,
};

static int __init catled_init(void)
{
    major_number = register_chrdev(0, DEVICE_NAME, &fops);

    gpio_request(RED_LED, "red_led");
    gpio_request(GREEN_LED, "green_led");

    gpio_direction_output(RED_LED, 0);
    gpio_direction_output(GREEN_LED, 0);

    printk(KERN_INFO "catled: module loaded\n");
    return 0;
}

//module cleanup function that turns off the leds and releases gpio pins
static void __exit catled_exit(void)
{
    gpio_set_value(RED_LED, 0);
    gpio_set_value(GREEN_LED, 0);

    gpio_free(RED_LED);
    gpio_free(GREEN_LED);

    unregister_chrdev(major_number, DEVICE_NAME);
    printk(KERN_INFO "catled: module unloaded\n");
}

module_init(catled_init);
module_exit(catled_exit);

//kernel module metadata
MODULE_LICENSE("GPL");
MODULE_AUTHOR("sam mooney");
MODULE_DESCRIPTION("simple LED control LKM for cat detection camera system");
