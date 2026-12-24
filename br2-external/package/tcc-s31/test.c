#include <stdio.h>
#include <math.h>
int main(void) {
    float f = 1.5f; double d = 3.14159; long long q = 123456789012345LL; long double ld = 2.5L;
    printf("float %f double %.5f sqrt %.6f\n", f * 2, d * 2, sqrt(2.0));
    printf("long long %lld /7 %lld  long double %Lf\n", q, q / 7, ld * 2);
    return 0;
}
