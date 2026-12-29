#include "render.hpp"
#include <chrono>
#include <cassert>
#include <fstream>
double now(){return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count();}
void Frame::lensBand(int lo,int hi){for(int y=lo;y<hi;y++)for(int x=0;x<width;x++)image[y*width+x]=lensPixel(image[y*width+x],x,y);}
void ppm(Frame&f,const char*path){FILE*o=fopen(path,"wb");assert(o);fprintf(o,"P6\n%d %d\n255\n",f.width,f.height);for(unsigned q:f.image){unsigned char rgb[3]={(unsigned char)q,(unsigned char)(q>>8),(unsigned char)(q>>16)};fwrite(rgb,1,3,o);}fclose(o);}
struct Vertex{float x,y,z,u,v,nx,ny,nz,r,g,b;};
struct Triangle{uint32_t role;Vertex pts[3];};
static_assert(sizeof(Triangle)==136);
int main(int argc,char**argv){
 assert(argc==3);int mode=atoi(argv[2]);assert(mode>=0&&mode<=1);
 std::ifstream input(argv[1],std::ios::binary);char magic[8];uint32_t n=0;
 input.read(magic,8);assert(!memcmp(magic,"FXTRI02\0",8));input.read(reinterpret_cast<char*>(&n),4);assert(n>1000&&n<1500000);
 std::vector<Triangle> tt(n);input.read(reinterpret_cast<char*>(tt.data()),sizeof(Triangle)*n);assert(input.good()&&input.peek()==EOF);
 auto w=std::make_unique<Park>();auto f=std::make_unique<Frame>(*w,Frame::DistrictProbeTag{});f->resolution(1);
 f->useLuminar=true;assert(f->texmatActive()&&f->texmatBank.tile(77));f->t=12;f->wet=0;f->fogRamp=0;f->haze={137,153,164};
 V min{1000,1000,1000},max{-1000,-1000,-1000};for(size_t ti=0;ti<tt.size();ti++)for(auto&v:tt[ti].pts){min.x=std::min(min.x,v.x);min.y=std::min(min.y,v.y);min.z=std::min(min.z,v.z);max.x=std::max(max.x,v.x);max.y=std::max(max.y,v.y);max.z=std::max(max.z,v.z);}
 V target=mode==0?(min+max)*.5f:V{0.20359671115875244f,1.960100022315979f,-0.071144700050354f};V delta=mode==0?V{2.8f,1.3f,3.6f}:V{.22f,.14f,.26f};
 V eye=target+delta;f->eye=eye;f->forward=(target-eye).normal();f->right=f->forward.side().normal();f->up=cross(f->right,f->forward).normal();f->focus=f->width*1.03f;
 V src=target+(mode==0?V{-1.2f,2.3f,2.5f}:V{-.12f,.18f,.20f});f->regionalLights.clear();f->regionalLights.push_back({src,1.f});
 auto bg=std::vector<unsigned>(f->width*f->height,pack(V{54,62,73}));std::vector<unsigned> prev;std::vector<float> prevDepth;
 for(int on=0;on<=1;on++){
  f->tris.clear();for(auto& bin:f->bins)bin.clear();f->image=bg;f->depth.assign(bg.size(),0.f);f->texmatShaded.fill(0);for(auto& q:f->wheelSamples)q.fill(0);f->useLuminar=on;
  auto start=now();for(auto&t:tt){
   assert(t.role>=71&&t.role<=77);auto v=[&](int i){return V{t.pts[i].x,t.pts[i].y,t.pts[i].z};};
   auto point=[&](int i){const auto&q=t.pts[i];V nn{q.nx,q.ny,q.nz};assert(fabsf(nn.dot(nn)-1.f)<.0001f);const float lum=.72f+.36f*clamp(nn.dot((src-v(i)).normal()));V tint=V{q.r,q.g,q.b}*lum;return Point{f->camera(v(i)),q.u,q.v,tint};};
   f->tri(point(0),point(1),point(2),Frame::DIESEL_FIRST+t.role-66,.03f);
  }
  f->raster();size_t non=0,delta=0;for(size_t j=0;j<bg.size();j++){non+=f->image[j]!=bg[j];if(on)delta+=f->image[j]!=prev[j];}
  printf("Luminar=%d triangles=%u submitted=%zu visible=%zu changed=%zu samples=%llu ms=%.2f\n",on,n,f->tris.size(),non,delta,(unsigned long long)f->texmatPixels(),(now()-start)*1000);
  assert(non>1000);if(on){assert(delta>150&&f->texmatPixels()>800);assert(prevDepth==f->depth);}else assert(f->texmatPixels()==0);
  unsigned long long roles[12]={};for(int ri=0;ri<12;ri++)for(auto x:f->wheelSamples[ri])roles[ri]+=x;
  for(int i=5;i<12;i++)printf("role[%d]=%llu ",i+66,roles[i]);printf("\n");
  prevDepth=f->depth;
  ppm(*f,on?"on.ppm":"off.ppm");prev=f->image;
 }
}
