#include "texmat.hpp"
#include <cassert>
#include <cstdio>
#include <cstring>
int main(int argc,char**argv){assert(argc==4);texmat::Bank original,local,broken; assert(original.load(argv[1]));assert(local.load(argv[2]));assert(!broken.load(argv[3]));unsigned equal=0,checks=0;for(unsigned p=0;p<75;p++)for(unsigned m=0;m<=6;m++){const auto*a=original.tile(p,m),*b=local.tile(p,m);assert(bool(a)==bool(b));if(a){assert(!memcmp(a,b,(64u>>m)*(64u>>m)*4));equal++;}}
const unsigned rough[]={87,110,46};for(unsigned p=75;p<78;p++)for(unsigned m=0;m<=6;m++){auto*q=local.tile(p,m);assert(q);for(int u=-11;u<=11;u++)for(int v=-11;v<=11;v++){auto*s=local.sample(p,u*.071f,v*.063f,m);assert(s[0]==128&&s[1]==128&&s[2]==rough[p-75]&&s[3]==255);checks++;}printf("role=%u page=%u mip=%u roughness=%u AO=%u\n",p-74,p,m,q[2],q[3]);}printf("unchanged_original_mips=%u exact_native_sample_checks=%u corrupted_page_bank_rejected=1\n",equal,checks);}
