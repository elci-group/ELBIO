#include "curved.hpp"
#include <iostream>
#include <map>
#include <set>
#include <cmath>
namespace T=rugid::tree;namespace C=T::curved;
int main(){
 auto s=T::make_tree(0xB10C,0x255BADB33Full,T::Species::BlackPoplar,45*T::HOURS_PER_YEAR,200*24);
 auto bs=C::branches(s);std::map<uint16_t,C::CubicBranch> seen;size_t attached=0,leaves=0;double sumArea=0,maxOffset=0,minOffset=1e9;
 std::set<uint64_t> ids;std::map<uint16_t,unsigned> counts;
 for(auto &b:bs)if(b.active){
  if(b.depth){T::require(C::length(T::minus(b.start_um,C::point_um(seen.at(T::parent_index(b.branch_index)),b.attach_q16)))==0,"branch attachment exact");++attached;}
  seen[b.branch_index]=b;
  if(!b.leaf_slots)continue;
  std::vector<C::CubicBranch> tw;
  for(unsigned g=0;g<(b.leaf_slots==30?3:88);g++){auto t=C::twiglet(s,b,g);auto &p=(g<8||b.leaf_slots==30)?b:tw.at((g-(g>=48?48:8))/5);T::require(C::length(T::minus(t.start_um,C::point_um(p,t.attach_q16)))==0,"twig attachment exact");T::require(t.radius_um0<=C::radius_um(p,t.attach_q16),"radius cap");tw.push_back(t);attached++;}
  for(unsigned k=1;k<=b.leaf_slots;k++){auto l=C::leaf(s,b,k);if(!l.living)continue;auto &t=tw.at(C::twig_group(b,k));auto a=C::point_um(t,C::twig_leaf_t(b,k));double off=C::length(T::minus(l.position_um,a))*1e-6;T::require(off>.021&&off<.081,"petiole offset");maxOffset=std::max(maxOffset,off);minOffset=std::min(minOffset,off);sumArea+=(l.blade_mm*.001)*(l.blade_mm*.001)*.44;T::require(ids.insert(l.id).second,"unique ID");leaves++;counts[b.branch_index]++;}
 }
 T::require(leaves>=300000&&leaves<=330000,"actual leaves");
 auto before=T::snapshot(s);auto choice=seen.rbegin()->second;T::require(choice.leaf_slots>80,"new terminal leaf");uint16_t slot=0;for(unsigned i=81;i<=880;i++)if(T::leaf_active(s,choice,i)){slot=i;break;}T::require(slot>80,"extra live slot");
 auto e=T::author(s,s.tick,T::Op::LeafLoss,choice.branch_index,slot,0);T::require(T::apply(s,e),"loss");T::require(!T::leaf_active(s,choice,slot),"extra loss");auto z=T::rehydrate(before);T::require(T::apply(z,T::decode(T::encode(e)))&&T::snapshot(z)==T::snapshot(s),"loss replay");
 auto p=T::author(s,s.tick,T::Op::Prune,2,0,0);T::require(T::apply(s,p)&&T::apply(z,p)&&T::snapshot(s)==T::snapshot(z),"prune replay");
 auto r=T::author(s,s.tick,T::Op::Restore,2,0,0);T::require(T::apply(s,r)&&T::apply(z,r)&&T::snapshot(s)==T::snapshot(z),"restore replay");
 unsigned min=880,max=0;for(auto q:counts){min=std::min(min,q.second);max=std::max(max,q.second);}
 std::cout<<"exact_woody_attachments="<<attached<<" distinct_living_leaves="<<leaves<<" terminal_branch_count="<<counts.size()<<" min_leaf_slots="<<min<<" max_leaf_slots="<<max<<" petiole_offset_mm_min="<<minOffset*1000<<" max="<<maxOffset*1000<<" representative_projected_leaf_area_m2="<<sumArea<<" new_slot_loss_replay=1 prune_restore_replay=1\n";
}
