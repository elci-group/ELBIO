#pragma once
#include <array>
#include <cstdio>
#include <cstring>
#include <cstdint>
#if !defined(POLLO_PS4) || defined(TEEF_PS4_MAP_LOADERS)
#define TEEF_MAP_IO 1
#include <zlib.h>
#endif
#ifdef POLLO_PS4
#define TEEF_MAP_FILE(name) "/app0/assets/misc/" name
#else
#define TEEF_MAP_FILE(name) "assets/" name
#endif

#if defined(TEEF_MAP_IO)
namespace teef_map_io {
class Lines {
 static constexpr size_t Chunk=16384;
 FILE* file=nullptr;
 z_stream z{};
 std::array<unsigned char,Chunk> in{},out{};
 size_t pos=0,available=0,decoded=0,encoded=0,limit;
 bool zip=false,init=false,done=false,bad=false;
 bool fill(){
   if(done||bad)return false;
   pos=available=0;
   if(!zip){
      available=fread(out.data(),1,Chunk,file);
      done=available==0;
      if(ferror(file))bad=true;
   }else {
      if(z.avail_in==0){
        z.avail_in=static_cast<unsigned>(fread(in.data(),1,Chunk,file));
        z.next_in=in.data();encoded+=z.avail_in;
        if(!z.avail_in||ferror(file)||encoded>limit){bad=true;return false;}
      }
      z.next_out=out.data();z.avail_out=Chunk;
      const auto rc=inflate(&z,Z_NO_FLUSH);
      available=Chunk-z.avail_out;
      if(rc==Z_STREAM_END){
         done=true;bad=z.avail_in!=0||fgetc(file)!=EOF||ferror(file);
      }else if(rc!=Z_OK)bad=true;
   }
   decoded+=available;
   if(decoded>limit)bad=true;
   return !bad;
 }
public:
 explicit Lines(const char* path,bool zipped,size_t maximum):limit(maximum),zip(zipped){
    file=fopen(path,"rb");if(!file)return;
    if(zip){init=inflateInit2(&z,15+16)==Z_OK;bad=!init;}
 }
 Lines(const Lines&)=delete; Lines& operator=(const Lines&)=delete;
 ~Lines(){if(init)inflateEnd(&z);if(file)fclose(file);}
 explicit operator bool() const {return file&&!bad;}
 bool getline(char* dst,size_t capacity){
   if(!file||bad||capacity<2)return false;
   size_t n=0;
   for(;;){
      if(pos==available){
         if(done){if(n)bad=true;return false;}
         if(!fill())return false;
         continue;
      }
      const unsigned char c=out[pos++];
      if(c==0||n+1>=capacity){bad=true;return false;}
      dst[n++]=char(c);
      if(c=='\n'){dst[n]=0;return true;}
   }
 }
 bool validEnd()const{return file&&done&&!bad&&pos==available;}
};
inline bool block(void* dst,size_t len,const void* src,size_t bytes){
   if(!len||!bytes||len>32u*1024*1024||bytes>16u*1024*1024)return false;
   uLongf decoded=len;uLong consumed=bytes;
   return uncompress2(static_cast<Bytef*>(dst),&decoded,static_cast<const Bytef*>(src),&consumed)==Z_OK
        && decoded==len&&consumed==bytes;
}
}
#endif
