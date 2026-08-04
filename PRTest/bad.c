#include <stdio.h>    

static void PrintMessage(void)
{
	int value = 10;

   printf("Hello\n");

	printf("%d\n", value);    

}

static int AddNumbers(int a, int b)
{
      return a + b;
}

int main(void)
{
	PrintMessage();

    return 0;
}