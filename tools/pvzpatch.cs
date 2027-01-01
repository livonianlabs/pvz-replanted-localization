// pvzpatch ORIGINAL PATCH OUTPUT
// Builds a modified Unity bundle (or plain file) from the player's own original file and a small patch.
// Build: csc /o+ pvzpatch.cs   (csc.exe ships with .NET Framework 4, part of Windows 10/11)
using System; using System.IO; using System.Text;
static class P {
  static uint U32(byte[] b,int o){return (uint)(b[o]<<24|b[o+1]<<16|b[o+2]<<8|b[o+3]);}
  static ulong U64(byte[] b,int o){return ((ulong)U32(b,o)<<32)|U32(b,o+4);}
  static void W32(Stream s,uint v){s.WriteByte((byte)(v>>24));s.WriteByte((byte)(v>>16));s.WriteByte((byte)(v>>8));s.WriteByte((byte)v);}
  static void W64(Stream s,ulong v){W32(s,(uint)(v>>32));W32(s,(uint)v);}
  static void Dec(byte[] s,int i,int n,byte[] d,int o,int dn){
    int e=i+n,oe=o+dn;
    while(i<e){ int t=s[i++],l=t>>4,x; if(l==15)do{x=s[i++];l+=x;}while(x==255);
      Buffer.BlockCopy(s,i,d,o,l); i+=l;o+=l; if(i>=e)break;
      int f=s[i]|s[i+1]<<8; i+=2; if(f==0)throw new Exception("lz4"); l=t&15; if(l==15)do{x=s[i++];l+=x;}while(x==255); l+=4;
      for(int k=0;k<l;k++,o++)d[o]=d[o-f]; }
    if(o!=oe)throw new Exception("lz4 size");
  }
  static void Len(MemoryStream m,int l){while(l>=255){m.WriteByte(255);l-=255;}m.WriteByte((byte)l);}
  static byte[] Enc(byte[] s,int b,int n){
    var m=new MemoryStream(n); var h=new int[65536]; for(int k=0;k<h.Length;k++)h[k]=-1;
    int i=b,a=b,e=b+n,lim=e-12;
    while(i<lim){ uint v=BitConverter.ToUInt32(s,i); int q=(int)((v*2654435761u)>>16),c=h[q]; h[q]=i;
      if(c<0||i-c>65535||BitConverter.ToUInt32(s,c)!=v){i++;continue;}
      int l=4; while(i+l<e-5&&s[c+l]==s[i+l])l++;
      int t=i-a; m.WriteByte((byte)(Math.Min(t,15)<<4|Math.Min(l-4,15))); if(t>=15)Len(m,t-15); m.Write(s,a,t);
      m.WriteByte((byte)(i-c));m.WriteByte((byte)((i-c)>>8)); if(l-4>=15)Len(m,l-19); i+=l;a=i; }
    int r=e-a; m.WriteByte((byte)(Math.Min(r,15)<<4)); if(r>=15)Len(m,r-15); m.Write(s,a,r); return m.ToArray();
  }
  static int headLen;
  static byte[] Decode(byte[] f){
    if(f.Length<50||Encoding.ASCII.GetString(f,0,7)!="UnityFS"){headLen=0;return f;}
    int p=8+4; while(f[p++]!=0){} while(f[p++]!=0){} headLen=p;
    int ci=(int)U32(f,p+8),ui=(int)U32(f,p+12); uint fl=U32(f,p+16); p=(p+20+15)&~15;
    if((fl&63)<2||(fl&63)>3||(fl&128)!=0)throw new Exception("bundle flags");
    var inf=new byte[ui]; Dec(f,p,ci,inf,0,ui); p+=ci; if((fl&512)!=0)p=(p+15)&~15;
    int n=(int)U32(inf,16); long tot=0; for(int k=0;k<n;k++)tot+=U32(inf,20+10*k);
    var d=new byte[tot]; int o=0;
    for(int k=0;k<n;k++){int u=(int)U32(inf,20+10*k),c=(int)U32(inf,24+10*k),g=inf[29+10*k]&63; if(g==0)Buffer.BlockCopy(f,p,d,o,u); else Dec(f,p,c,d,o,u); p+=c;o+=u;}
    return d;
  }
  static int Main(string[] a){
    try{
      byte[] f=File.ReadAllBytes(a[0]),s=Decode(f),t;
      using(var r=new BinaryReader(File.OpenRead(a[1]))){
        if(Encoding.ASCII.GetString(r.ReadBytes(4))!="PVZ1")throw new Exception("patch");
        t=new byte[r.ReadInt32()]; int dl=r.ReadInt32(); byte[] dir=r.ReadBytes(dl); int n=r.ReadInt32(),o=0;
        for(int k=0;k<n;k++){int from=r.ReadInt32(),len=r.ReadInt32(); if(from>=0)Buffer.BlockCopy(s,from,t,o,len); else Buffer.BlockCopy(r.ReadBytes(len),0,t,o,len); o+=len;}
        if(o!=t.Length)throw new Exception("size");
        if(headLen==0){File.WriteAllBytes(a[2],t);return 0;}
        const int B=131072; int c=(t.Length+B-1)/B; var z=new byte[c][]; var inf=new MemoryStream(); inf.Write(new byte[16],0,16); W32(inf,(uint)c);
        System.Threading.Tasks.Parallel.For(0,c,new System.Threading.Tasks.ParallelOptions{MaxDegreeOfParallelism=Math.Max(1,Environment.ProcessorCount/2)},k=>{z[k]=Enc(t,k*B,Math.Min(B,t.Length-k*B));});
        long data=0;
        for(int k=0;k<c;k++){int u=Math.Min(B,t.Length-k*B); bool raw=z[k].Length>=u; if(raw){z[k]=new byte[u];Buffer.BlockCopy(t,k*B,z[k],0,u);} W32(inf,(uint)u);W32(inf,(uint)z[k].Length);inf.WriteByte(0);inf.WriteByte((byte)(raw?0:3)); data+=z[k].Length;}
        inf.Write(dir,0,dir.Length); byte[] ib=inf.ToArray(),ic=Enc(ib,0,ib.Length);
        int p0=(headLen+20+15)&~15,p1=(p0+ic.Length+15)&~15;
        using(var w=new BufferedStream(File.Create(a[2]),1<<20)){ w.Write(f,0,headLen); W64(w,(ulong)(p1+data)); W32(w,(uint)ic.Length);W32(w,(uint)ib.Length);W32(w,0x243);
          for(int k=headLen+20;k<p0;k++)w.WriteByte(0); w.Write(ic,0,ic.Length); for(int k=p0+ic.Length;k<p1;k++)w.WriteByte(0); foreach(var x in z)w.Write(x,0,x.Length); }
      } return 0;
    }catch(Exception e){Console.Error.WriteLine(e.Message);return 1;}
  }
}
