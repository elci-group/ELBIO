#include "curved.hpp"
#include <iostream>
#include <cmath>
#include <fstream>
#include <iomanip>
#include <set>
#include <map>
#include <filesystem>
namespace T=rugid::tree;namespace C=T::curved;
void xyz(std::ostream& f,T::Vec3 p){f<<p.x<<' '<<p.z<<' '<<p.y;} // Blender Z up
void path(std::ostream& f,const C::CubicBranch& b,unsigned group,unsigned age){
 auto n=b.depth==0?48:b.depth==1?15:b.depth<=3?7:b.depth==4?4:2;
 unsigned nr=b.depth==0?32:b.depth==1?16:b.depth<=3?8:4;
 f<<"P "<<b.id<<" "<<group<<" "<<unsigned(b.depth)<<" "<<n<<" "<<nr<<"\n";
 for(int i=0;i<=n;i++){uint16_t t=uint16_t(i*65535/n);auto p=C::point_um(b,t);xyz(f,p);f<<' '<<C::radius_um(b,t);
  for(unsigned j=0;j<nr;j++){auto q=C::surface_um(b,t,j*32/nr);
   // Distinct native black poplar trunk anatomy: age-linked swellings and fissure relief.
   // Radial function is zero at top and bottom and does not change canonical attachment axes.
   if(b.depth==0&&age>=30){
    int32_t swell=0;for(unsigned k=0;k<3;k++){
     int y0=9000+int(k)*12300,dy=std::abs(int(t)-y0),a0=(k*9+7)%32,da=std::abs(int(j)-a0);da=std::min(da,32-da);
     if(dy<2600&&da<6)swell+=int32_t(int64_t(110000)*(2600-dy)*(6-da)/(2600*6));
    }
    int32_t rough=int32_t(T::mix(b.id^j*311ull^(i/3)*3001ull)%28001)-14000;
    if(t<5000){int phase=(j*5+3)%32;float ridge=.5f+.5f*std::cos(phase*6.28318530718f/32.f);swell+=int32_t((5000-t)/5000.f*ridge*ridge*220000);}
    auto d=T::minus(q,p);int32_t r=std::max(1,C::length(d));q=T::plus(q,T::scale(d,swell+rough,r));
   }
   f<<' ';xyz(f,q);
  }f<<"\n";
 }
}
int main(int argc,char**argv){
 std::filesystem::path out=argv[1];std::set<uint64_t> prev;
 auto s=T::make_tree(0xB10C,0x255BADB33Full,T::Species::BlackPoplar,9*T::HOURS_PER_YEAR,200*24);
 auto genesis=T::snapshot(s);T::Bytes journal;auto same=[&](T::State q){return T::snapshot(q)==T::snapshot(s);};
 for(unsigned age:{9u,45u}){
  if(age==45){T::append(s,journal,T::author(s,s.tick+36*T::HOURS_PER_YEAR,T::Op::Advance));}
  T::require(same(T::rehydrate(T::snapshot(s))),"snapshot");
  auto bs=C::branches(s);std::map<uint16_t,C::CubicBranch> seen;size_t count=0,leaf=0,twigs=0;std::set<uint64_t> ids;
  std::ofstream f(out/("stage"+std::to_string(age)+".txt"));
  for(auto& b:bs){if(!b.active)continue;++count;T::require(!b.depth||C::length(T::minus(b.start_um,C::point_um(seen.at(T::parent_index(b.branch_index)),b.attach_q16)))==0,"attachment");seen.emplace(b.branch_index,b);path(f,b,65535,age);ids.insert(b.id);
   if(b.leaf_slots){std::vector<C::CubicBranch> twig;
    for(unsigned g=0;g<(b.leaf_slots==30?3:88);g++){twig.push_back(C::twiglet(s,b,g));bool active=false;for(unsigned k=1;k<=b.leaf_slots;k++)if(C::twig_group(b,k)==g&&T::leaf_active(s,b,k)){active=true;break;}if((b.leaf_slots!=30&&g<8)||active){path(f,twig.back(),g,age);++twigs;}}
    for(unsigned k=1;k<=b.leaf_slots;k++){auto a=C::leaf(s,b,k);if(!a.living)continue;++leaf;ids.insert(a.id);auto p=C::point_um(twig[C::twig_group(b,k)],C::twig_leaf_t(b,k));
     f<<"L "<<a.id<<" ";xyz(f,p);f<<' ';xyz(f,a.position_um);f<<' '<<a.blade_mm<<' '<<a.yaw<<' '<<a.pitch<<"\n";
    }
   }
  }
  if(age==45){for(auto i:prev)T::require(ids.count(i),"identity monotonic");}
  prev=std::move(ids);
  std::cout<<"age="<<age<<" branches="<<count<<" twiglets="<<twigs<<" leaves="<<leaf<<" persistentIds="<<prev.size()<<" snapshot="<<T::hex(T::digest(T::snapshot(s)))<<"\n";
  auto snap=T::snapshot(s);std::ofstream g(out/("stage"+std::to_string(age)+".state"),std::ios::binary);g.write((char*)snap.data(),snap.size());
 }
 auto replay=T::rehydrate(genesis);for(size_t j=0;j<journal.size();j+=T::EVENT_SIZE)T::apply(replay,T::decode(T::Bytes(journal.begin()+j,journal.begin()+j+T::EVENT_SIZE)));
 T::require(same(replay),"journal exact");
 std::ofstream g(out/"journal.bin",std::ios::binary);g.write((char*)journal.data(),journal.size());
 std::cout<<"canonical journal exact replay\n";
}
