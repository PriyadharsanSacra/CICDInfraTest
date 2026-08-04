#include <stdio.h>

static void print_message(void)
{
    printf("Hello, World!\n");
}

static int add_numbers(int a, int b)
{
    return a + b;
}

int main(void)
{
    int result;

    result = add_numbers(10, 20);

    print_message();

    printf("Result = %d\n", result);

    return 0;
}