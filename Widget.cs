using System;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Windows.Forms;
using System.Net;
using System.Linq;
using System.Diagnostics;
using System.Web.Script.Serialization;
class Deck:Form {
 public class Quota {public string label; public double remaining; public long? reset;}
 public class Feed {public string provider;public long updated;public Quota[] windows;}
 public class Data {public Feed[] providers;}
 Data data;bool online,busy;int cols=2;Point drag;
 string[] names={"Claude Code","AG / Gemini","Codex","AG / Claude+GPT"},ids={"claude","antigravity","codex","antigravity"},colors={"#FF9975","#78B7FF","#57E5BF","#C6A1FF"};
 NotifyIcon tray=new NotifyIcon();Timer tick=new Timer();
 const string url="http://127.0.0.1:8767/";
 void Fit(int n){cols=n;Size=new Size(16+n*152,44+4/n*134);var r=Screen.FromControl(this).WorkingArea;Left=Math.Max(r.Left,Math.Min(Left,r.Right-Width));Top=Math.Max(r.Top,Math.Min(Top,r.Bottom-Height));Invalidate();}
 void ChangeLayout(){Fit(6-cols);Left=Screen.PrimaryScreen.WorkingArea.Right-Width;visibleWidth=Width;Region=null;until=clock.ElapsedMilliseconds+2000;}  bool quitting;
 long nextCheck;
 [System.Runtime.InteropServices.DllImport("user32.dll")] static extern bool SetWindowPos(IntPtr h,IntPtr after,int x,int y,int w,int height,uint flags);
 [System.Runtime.InteropServices.DllImport("user32.dll")] static extern bool ShowWindow(IntPtr h,int mode);
 [System.Runtime.InteropServices.DllImport("user32.dll")] static extern IntPtr WindowFromPoint(Point p);
 protected override bool ShowWithoutActivation {get{return true;}}
 void KeepTab(){
   if(quitting||clock.ElapsedMilliseconds<nextCheck||ContextMenuStrip.Visible||moving)return;
   nextCheck=clock.ElapsedMilliseconds+500;
   if(!Visible)Show();
   if(WindowState==FormWindowState.Minimized)ShowWindow(Handle,4);
   var r=Screen.PrimaryScreen.WorkingArea;
   if(Right!=r.Right||Top<r.Top||Bottom>r.Bottom)Location=new Point(r.Right-Width,Math.Max(r.Top,Math.Min(Top,r.Bottom-Height)));
   if(WindowFromPoint(PointToScreen(new Point(Width-6,Height/2)))!=Handle){TopMost=false;TopMost=true;
     SetWindowPos(Handle,new IntPtr(-1),0,0,0,0,19);}
 }
 protected override void OnFormClosing(FormClosingEventArgs e){
   if(!quitting&&e.CloseReason==CloseReason.UserClosing){
     e.Cancel=true;fixedOpen=false;until=0;visibleWidth=14;Region=Outline();Invalidate();
   }
   base.OnFormClosing(e);
 }
 void Toggle(){until=clock.ElapsedMilliseconds+3000;visibleWidth=Width;Region=null;Show();TopMost=true;Invalidate();}
 void Panel(){Process.Start(url);}
 Timer slide=new Timer();
 bool fixedOpen=false;
 int visibleWidth=14;
 Stopwatch clock=Stopwatch.StartNew();
 long until=0;
 GraphicsPath Capsule(){
   var p=new GraphicsPath();
   int x=Width-15,y=Height/2-31;
   p.AddArc(x,y,14,14,180,180);
   p.AddArc(x,y+47,14,14,0,180);
   p.CloseFigure();return p;
 }
 Region Outline(){using(var p=Capsule())return new Region(p);}
 void Light(Graphics g){
   int x=Width-8,y=Height/2;
   Color c=C(Alert());
   using(var p=Capsule())
   using(var fill=new LinearGradientBrush(new Rectangle(Width-15,y-31,14,62),C("#344052"),C("#080E18"),0f))
   using(var rim=new Pen(C("#566378"),1)){
     g.FillPath(fill,p);g.DrawPath(rim,p);
   }
   for(int i=11;i>=3;i-=2)
   using(var pen=new Pen(Color.FromArgb(i==3?235:18,c),i)){
     pen.StartCap=pen.EndCap=LineCap.Round;
     g.DrawLine(pen,x,y-13,x,y+13);
   }
   using(var pen=new Pen(Color.FromArgb(140,Color.White),1))g.DrawLine(pen,x,y-12,x,y+12);
   using(var b=new SolidBrush(Color.FromArgb(155,c))){
     g.FillEllipse(b,x-1,y-22,2,2);g.FillEllipse(b,x-1,y+20,2,2);
   }
 } Rectangle Tab {get{return new Rectangle(Width-22,Height/2-42,22,84);}}
 MouseButtons previous=MouseButtons.None;
 void DetectOutside(Point pt,MouseButtons buttons){
   bool pressed=(buttons & ~previous)!=MouseButtons.None;
   previous=buttons;
   if(!pressed||moving||visibleWidth==14||ContextMenuStrip.Visible)return;
   if(new Rectangle(Width-visibleWidth,0,visibleWidth,Height).Contains(pt))return;
   fixedOpen=false;until=0;visibleWidth=14;Region=Outline();Invalidate();
 }
 void VerifyOutside(){
   foreach(bool pinned in new[]{false,true}){
     visibleWidth=Width;fixedOpen=pinned;Region=null;
     DetectOutside(new Point(40,40),MouseButtons.Left);
     if(visibleWidth!=Width)throw new Exception("inside");
     DetectOutside(Point.Empty,MouseButtons.None);
     DetectOutside(new Point(-1,100),MouseButtons.Left);
     if(visibleWidth!=14||fixedOpen||until!=0)throw new Exception("outside");
     DetectOutside(Point.Empty,MouseButtons.None);
   }
 } void Step(Point pt,long ms){
   if(fixedOpen||moving||ContextMenuStrip.Visible||(visibleWidth==14?Tab.Contains(pt):new Rectangle(Width-visibleWidth,0,visibleWidth,Height).Contains(pt)))until=ms+2000;
   int goal=ms<until?Width:14;
   int delta=goal-visibleWidth;
   if(delta==0)return;
   visibleWidth+=Math.Sign(delta)*Math.Min(Math.Abs(delta),Math.Max(3,(int)Math.Ceiling(Math.Abs(delta)*.27)));
   Region=visibleWidth==14?Outline():new Region(new Rectangle(Width-visibleWidth,0,visibleWidth,Height));
   Invalidate();
 }
 string Alert(){
   if(!online||data==null)return "#98A5B9";
   long now=DateTimeOffset.UtcNow.ToUnixTimeSeconds();
   var valid=data.providers.Where(p=>now-p.updated<=900).SelectMany(p=>p.windows).Where(q=>!(q.reset<=now)).ToArray();
   double low=valid.Select(q=>q.remaining).DefaultIfEmpty(101).Min();
   return low<=10?"#FF586C":low<=20?"#FFCA45":valid.Length<8?"#98A5B9":"#61DEB0";
 }
 void CheckDrawer(){
   var away=new Point(-10,-10);
   visibleWidth=14;until=0;
   for(int k=0;k<40;k++)Step(new Point(Width-4,Height/2),100);
   if(visibleWidth!=Width)throw new Exception("hover");
   Step(away,2099);if(visibleWidth!=Width)throw new Exception("delay");
   OnMouseDown(new MouseEventArgs(MouseButtons.Left,1,Width-100,20,0));
   Step(away,5000);if(visibleWidth!=Width)throw new Exception("pin");
   OnMouseDown(new MouseEventArgs(MouseButtons.Left,1,Width-100,20,0));
   for(int k=0;k<40;k++)Step(away,9000);
   if(visibleWidth!=14||!Region.IsVisible(Width-3,Height/2)||Region.IsVisible(20,20))throw new Exception("close");
 }
 Deck(){
 Text="AI Usage Monitor";DoubleBuffered=true;FormBorderStyle=FormBorderStyle.None;StartPosition=FormStartPosition.Manual;TopMost=true;BackColor=C("#101520");ShowInTaskbar=false;
 Fit(2);var a=Screen.PrimaryScreen.WorkingArea;Location=new Point(a.Right-Width,a.Top+(a.Height-Height)/2);
 visibleWidth=Width;until=2500;slide.Interval=16;slide.Tick+=(s,e)=>{KeepTab();if(Visible){var pt=PointToClient(Cursor.Position);DetectOutside(pt,Control.MouseButtons);Step(pt,clock.ElapsedMilliseconds);}};slide.Start();var m=new ContextMenuStrip();ContextMenuStrip=m;
 m.Items.Add("Grade / linha",null,(s,e)=>ChangeLayout());

 m.Items.Add("Transparência",null,(s,e)=>Opacity=Opacity>.95?.85:Opacity>.8?.7:1);
 m.Items.Add("Abrir painel",null,(s,e)=>Panel());

 var menuTray=new ContextMenuStrip();menuTray.Items.Add("Mostrar painel",null,(s,e)=>Toggle());menuTray.Items.Add("Sair do widget",null,(s,e)=>{quitting=true;Close();});
 tray.Icon=SystemIcons.Application;tray.Text=Text;tray.ContextMenuStrip=menuTray;tray.MouseClick+=(s,e)=>{if(e.Button==MouseButtons.Left)Toggle();};
 tick.Interval=15000;tick.Tick+=(s,e)=>Read();Shown+=(s,e)=>{tray.Visible=true;tick.Start();Read();};FormClosed+=(s,e)=>{tick.Stop();tray.Dispose();};
 }
 async void Read(){if(busy)return;busy=true;try{using(var w=new WebClient()){w.Proxy=null;w.Encoding=System.Text.Encoding.UTF8;var d=new JavaScriptSerializer().Deserialize<Data>(await w.DownloadStringTaskAsync(url+"api/usage"));if(d.providers==null)throw new Exception();data=d;online=true;}}catch{online=false;}busy=false;Invalidate();}
 protected override void OnMouseDown(MouseEventArgs e){if(e.Button!=MouseButtons.Left)return;if(visibleWidth!=Width){until=clock.ElapsedMilliseconds+2000;return;}if(e.Y<41&&e.X>=Width-124&&e.X<=Width-78){fixedOpen=!fixedOpen;Invalidate();return;}if(e.Y>=41){Panel();return;}if(e.X>Width-40){fixedOpen=false;until=0;visibleWidth=14;Region=Outline();Invalidate();return;}if(e.X>Width-78){ContextMenuStrip.Show(this,e.Location);return;}drag=e.Location;moving=true;}
 bool moving;
 protected override void OnMouseMove(MouseEventArgs e){if(moving&&e.Button==MouseButtons.Left)Top=Math.Max(Screen.PrimaryScreen.WorkingArea.Top,Math.Min(Screen.PrimaryScreen.WorkingArea.Bottom-Height,Top+e.Y-drag.Y));}
 protected override void OnMouseUp(MouseEventArgs e){moving=false;}
 static Color C(string s){return ColorTranslator.FromHtml(s);}
 static void Txt(Graphics g,string t,int x,int y,int size,string color){using(var f=new Font("Segoe UI",size,size>=13?FontStyle.Bold:FontStyle.Regular,GraphicsUnit.Pixel))using(var b=new SolidBrush(C(color)))g.DrawString(t,f,b,x,y);}
 static void Box(Graphics g,int x,int y,int w,int h,string color){using(var b=new SolidBrush(C(color)))g.FillRectangle(b,x,y,w,h);}
 protected override void OnPaint(PaintEventArgs e){
 var g=e.Graphics;g.SmoothingMode=SmoothingMode.AntiAlias;g.TextRenderingHint=System.Drawing.Text.TextRenderingHint.ClearTypeGridFit;
 if(visibleWidth==14){Light(g);return;}g.TranslateTransform(Width-visibleWidth,0);Txt(g,fixedOpen?"Soltar":"Fixar",Width-119,12,12,fixedOpen?"#FFCA45":"#EDF4FF"); Txt(g,"AI  /  USAGE",12,11,13,"#EDF4FF");Txt(g,online?"SALDO":"SEM CONEXÃO",109,13,11,online?"#7DE3CA":"#A4AEC0");Txt(g,"•••",Width-66,10,14,"#BBC9DE");Txt(g,"−",Width-31,6,20,"#BBC9DE");
 long now=DateTimeOffset.UtcNow.ToUnixTimeSeconds();
 for(int i=0;i<4;i++){
 int x=12+i%cols*152,y=41+i/cols*134;
 using(var path=new GraphicsPath()){path.AddArc(x,y,24,24,180,90);path.AddArc(x+120,y,24,24,270,90);path.AddArc(x+120,y+102,24,24,0,90);path.AddArc(x,y+102,24,24,90,90);path.CloseFigure();using(var b=new SolidBrush(C("#1D2739")))g.FillPath(b,path);}
 var p=data==null?null:data.providers.FirstOrDefault(item=>item.provider==ids[i]);bool stale=!online||p==null||now-p.updated>900;
 Txt(g,names[i],x+9,y+8,13,colors[i]);
 for(int j=0;j<2;j++){
 string label=(i==1?"Gemini · ":i==3?"Claude/GPT · ":"")+(j==0?"5 horas":"7 dias");
 var q=p==null?null:p.windows.FirstOrDefault(item=>item.label==label);
 bool ok=q!=null&&!(q.reset<=now);double v=ok?q.remaining:0;
 string color=stale||!ok?"#98A5B9":v<=10?"#FF7186":v<=20?"#FFCA65":"#61DEB0";
 string pct=ok?v.ToString("0.#")+"%":"—";
 if(j==0){
 Txt(g,pct,x+8,y+24,27,stale?color:"#F2F6FF");Txt(g,"5 h",x+109,y+36,12,"#ABBCD4");
 var t=TimeSpan.FromMinutes(Math.Ceiling((((q==null?null:q.reset)??now)-now)/60.0));
 Txt(g,stale?"Desatualizado":!ok?"Aguardando":q.reset==null?"Sem horário":"Renova em "+t.Hours+"h "+t.Minutes+"m",x+9,y+64,11,"#BECCE0");
 }else Txt(g,"7 dias    "+pct,x+9,y+86,13,color);
 int by=y+(j==0?59:109);Box(g,x+11,by,122,4,"#38465D");Box(g,x+11,by,(int)Math.Round(1.22*v),4,color);
 }}}
 static bool DashboardReady(){
   try {
     var request=(HttpWebRequest)WebRequest.Create(url+"api/usage");
     request.Proxy=null;
     request.Timeout=1000;
     request.ReadWriteTimeout=1000;
     request.AllowAutoRedirect=false;
     using(var response=request.GetResponse())
     using(var reader=new System.IO.StreamReader(response.GetResponseStream())){
       var state=new JavaScriptSerializer().Deserialize<Data>(reader.ReadToEnd());
       return state!=null && state.providers!=null;
     }
   } catch(Exception) { return false; }
 }

 static bool EnsureDashboard(){
   bool owner;
   using(var gate=new System.Threading.Mutex(true,"AIUsageMonitorStartup",out owner)){
     if(!owner)return false;
     if(DashboardReady())return true;
     var root=AppDomain.CurrentDomain.BaseDirectory.TrimEnd('\\');
     try{
       var start=new ProcessStartInfo(
         System.IO.Path.Combine(Environment.SystemDirectory,"wsl.exe"),
         "--cd \""+root+"\" --exec bash iniciar.sh");
       start.UseShellExecute=false;
       start.CreateNoWindow=true;
       using(var server=Process.Start(start)){
         var timer=Stopwatch.StartNew();
         while(timer.ElapsedMilliseconds<30000){
           if(DashboardReady())return true;
           if(server.HasExited)break;
           System.Threading.Thread.Sleep(400);
         }
       }
     } catch(System.ComponentModel.Win32Exception) { }
     MessageBox.Show("Check WSL and port 8767. Run bash iniciar.sh in Ubuntu to diagnose.\nVerifique o WSL e a porta 8767. Execute bash iniciar.sh no Ubuntu para diagnosticar.","AI Usage Monitor");
     return false;
   }
 }
 [STAThread] static void Main(string[] args){Application.EnableVisualStyles();if(args.Length==0&&!EnsureDashboard())return;bool first;using(var gate=new System.Threading.Mutex(true,"AIUsageHalo"+(args.Length>0&&args[0]=="test"?"Test":""),out first)){if(!first)return;var d=new Deck();if(args.Length>0&&args[0]=="pin"){d.fixedOpen=true;}else if(args.Length>0){d.Shown+=(s,e)=>{d.ChangeLayout();d.ChangeLayout();d.CheckDrawer();d.VerifyOutside();using(var image=new Bitmap(d.Width,d.Height)){d.DrawToBitmap(image,d.ClientRectangle);if(d.Region.IsVisible(d.Width-15,d.Height/2-31)||!d.Region.IsVisible(d.Width-8,d.Height/2))throw new Exception("shape");}d.Toggle();d.Close();if(!d.Visible||d.visibleWidth!=14||!d.TopMost)throw new Exception("tab");d.Toggle();var t=new Timer{Interval=2500};t.Tick+=(a,b)=>{using(var bmp=new Bitmap(d.Width,d.Height))d.DrawToBitmap(bmp,d.ClientRectangle);Environment.ExitCode=d.online&&d.data.providers.Sum(p=>p.windows.Length)==8?0:1;d.quitting=true;d.Close();};t.Start();};}Application.Run(d);}}
}







