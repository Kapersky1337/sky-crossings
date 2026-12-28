// Procedural, illustrative terrain. Coordinates are intentionally dimensionless.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <vector>
using namespace std;
struct V{
 double x,y,z;
 V operator+(V a)const{return{x+a.x,y+a.y,z+a.z};}
 V operator-(V a)const{return{x-a.x,y-a.y,z-a.z};}
 V operator*(double f)const{return{x*f,y*f,z*f};}
 double dot(V a)const{return x*a.x+y*a.y+z*a.z;}
 V unit()const{return *this*(1/sqrt(dot(*this)+1e-18));}
};
double hash3(int x,int y,int z){
 uint32_t h=unsigned(x)*171457u+unsigned(y)*2654435761u+unsigned(z)*19349663u;
 h=(h^(h>>15))*2246822519u;h=(h^(h>>13))*3266489917u;
 return double(h^(h>>16))/2147483648.-1;
}
double sm(double x){return x*x*(3-2*x);}
double noise(V p){
 int x=floor(p.x),y=floor(p.y),z=floor(p.z);
 double u=sm(p.x-x),v=sm(p.y-y),w=sm(p.z-z);
 double a=0;
 for(int i=0;i<2;i++)for(int j=0;j<2;j++)for(int k=0;k<2;k++)
 a+=(i?u:1-u)*(j?v:1-v)*(k?w:1-w)*hash3(x+i,y+j,z+k);
 return a;
}
double terrain(V p){
 double f=1.86,b=.20,q=0;
 for(int i=0;i<10;i++){
  double n=noise(p*f+V{13.81,6.12,9.88});
  q+=b*(.48*n+.74*(.34-abs(n)));
  f*=2.07;b*=.534;
 }
 return q;
}
int main(){
 constexpr int N=1800;
 vector<float> depth(N*N,-10);
 for(int j=0;j<3600;j++){
  double v=M_PI*(j/3600.-.5),y=sin(v),r=cos(v);
  for(int i=0;i<4100;i++){
   double a=(i/4100.-.5)*3.94;
   V p{r*sin(a),y,r*cos(a)};
   double waist=1-.105*exp(-pow((p.x-.12)/.20,2));
   double scale=1+terrain(p);
   V m=V{p.x*1.04,p.y*.68*waist-.04*p.x,p.z*.74*waist}*scale;
   double u=.89*m.x+.456*m.y,w=.89*m.y-.456*m.x;
   int x=round(N*(.5+u*.428)),l=round(N*(.5-w*.428));
   for(int b=0;b<2;b++)for(int c=0;c<2;c++)if(x>=0&&x<N-1&&l>=0&&l<N-1){
    float &z=depth[(l+b)*N+x+c];z=max(z,float(m.z*N*.428));
   }
  }
 }
 V light=V{-.84,-.74,.13}.unit();
 for(int y=0;y<N;y++)for(int x=0;x<N;x++){
  array<unsigned char,4> rgba{};
  float z=depth[y*N+x];
  if(z>-10&&x>5&&y>5&&x<N-5&&y<N-5){
   auto grad=[&](int d){
    return V{depth[y*N+x-d]-depth[y*N+x+d],depth[(y-d)*N+x]-depth[(y+d)*N+x],2.*d}.unit();};
   V n=(grad(1)*.36+grad(2)*.35+grad(4)*.29).unit();
   double shadow=1;
   for(double t=3;t<1350;t=t*1.038+1){
    int a=x+light.x*t,b=y+light.y*t;
    if(a<0||b<0)break;
    shadow=min(shadow,clamp(.55+5*(z+t*light.z-depth[b*N+a]+1)/t,0.,1.));
    if(shadow==0)break;
   }
   double fleck=hash3(x,y,1);
   double sun=pow(max(0.,n.dot(light)),.9)*shadow*(.82+fleck*.129+.18*noise(V{x*.013,y*.013,.1}));
   double edge=max(0.,1-n.z),rim=max(0.,n.x*.95+n.y*.14);
   double fill=(1.+fleck*.29)*(.16+.85*max(0.,n.dot(V{.56,-.65,.29})));
   double col[]={4+sun*242+fill*24+rim*edge*23,8+sun*228+fill*31+rim*edge*42,14+sun*210+fill*40+rim*edge*52};
   for(int i=0;i<3;i++)rgba[i]=clamp(col[i],0.,255.);
   rgba[3]=255;
  }
  fwrite(&rgba[0],4,1,stdout);
 }
}
