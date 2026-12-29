#include "render.hpp"
#include <fstream>
#include <zlib.h>
#include <cassert>
void Frame::lensBand(int lo,int hi){for(int y=lo;y<hi;y++)for(int x=0;x<width;x++)image[y*width+x]=lensPixel(image[y*width+x],x,y);}
struct Vertex{float x,y,z,u,v;};struct Triangle{unsigned char role,r,g,b;Vertex pts[3];};static_assert(sizeof(Triangle)==64);
int main(int argc,char**argv){
 assert(argc==3);gzFile in=gzopen(argv[1],"rb");assert(in);char magic[8];uint32_t n;assert(gzread(in,magic,8)==8);assert(!memcmp(magic,"WLTRI01\0",8));assert(gzread(in,&n,4)==4);assert(n&&n<3000000);
 std::vector<Triangle> t(n);size_t needed=sizeof(Triangle)*n,done=0;while(done<needed){int z=gzread(in,(char*)t.data()+done,std::min((size_t)(1<<20),needed-done));assert(z>0);done+=z;}assert(gzgetc(in)==-1);gzclose(in);
 auto p=std::make_unique<Park>();auto f=std::make_unique<Frame>(*p,Frame::DistrictProbeTag{});f->resolution(1);
 f->useLuminar=true;assert(f->texmatActive());for(unsigned i=66;i<78;i++)for(unsigned m=0;m<7;m++)assert(f->texmatBank.tile(i,m));
 float x0=1e9,x1=-1e9,z0=1e9,z1=-1e9,y0=1e9,y1=-1e9;for(auto&tt:t)for(auto &q:tt.pts){x0=min(x0,q.x);x1=max(x1,q.x);z0=min(z0,q.z);z1=max(z1,q.z);y0=min(y0,q.y);y1=max(y1,q.y);}float span=max(x1-x0,z1-z0);V look={(x0+x1)/2,(y0+y1)/2,(z0+z1)/2};f->eye=look+V{span*.15f,span*1.04f,span*.74f}; f->forward=(look-f->eye).normal();f->right=f->forward.side().normal();f->up=cross(f->right,f->forward).normal();f->focus=f->width*.77f;f->t=12;f->wet=0;f->fogRamp=0;
 look=V{0,.52f,0};f->eye=V{3.0f,1.9f,4.6f};f->forward=(look-f->eye).normal();f->right=f->forward.side().normal();f->up=cross(f->right,f->forward).normal();f->focus=f->width*1.15f;V sun={-3,5,6};f->regionalLights.clear();f->regionalLights.push_back({sun,240.f});
 std::vector<unsigned> bg(f->width*f->height,pack(V{157,186,211})),prior;
 for(int on=0;on<=1;on++){f->image=bg;f->depth.assign(bg.size(),0.f);f->tris.clear();for(auto&bin:f->bins)bin.clear();f->texmatShaded.fill(0);for(auto&a:f->wheelSamples)a.fill(0);f->useLuminar=on;
  for(auto&x:t){auto v=[&](int i){return V{x.pts[i].x,x.pts[i].y,x.pts[i].z};};V a=v(0),b=v(1),c=v(2);V normal=cross(b-a,c-a).normal();V tint=V{float(x.r),float(x.g),float(x.b)}*(.55f+.45f*clamp(normal.dot((sun-(a+b+c)*(1.f/3)).normal())));
   auto q=[&](int i){return Point{f->camera(v(i)),x.pts[i].u,x.pts[i].v,tint};};f->tri(q(0),q(1),q(2),Frame::DIESEL_FIRST+x.role-66,.03f);}
  f->raster();size_t delta=0,pixels=0;for(size_t j=0;j<bg.size();j++){pixels+=f->image[j]!=bg[j];if(on)delta+=f->image[j]!=prior[j];}
  printf("Luminar=%d input=%u submitted=%zu visible=%zu changed=%zu texmat_samples=%llu\n",on,n,f->tris.size(),pixels,delta,(unsigned long long)f->texmatPixels());assert(pixels>1000);if(on)assert(delta>100&&f->texmatPixels()>1000);else assert(!f->texmatPixels());
  auto name=on?"on.ppm":"off.ppm";FILE*out=fopen(name,"wb");fprintf(out,"P6\n%d %d\n255\n",f->width,f->height);for(auto q:f->image){unsigned char c[3]={(unsigned char)q,(unsigned char)(q>>8),(unsigned char)(q>>16)};fwrite(c,1,3,out);}fclose(out);prior=f->image;
 }
}
