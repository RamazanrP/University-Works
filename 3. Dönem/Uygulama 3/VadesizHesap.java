package Uygulama_3;

public class VadesizHesap implements Hesap{
    public static final double EKSI_LIMIT = 500.0;
    private String sahip;
    private double bakiye;
    private paraBirimi birim;

    public VadesizHesap(String sahip, paraBirimi birim){
        this.sahip = sahip;
        this.birim = birim;
        this.bakiye = bakiye = 0.0;
    }

    public String getSahip(){
        return this.sahip;
    }
    public double getBakiye(){ return  this.bakiye;}
    public paraBirimi getParaBirimi(){ return this.birim; }
    public void paraYatir(double tutar){
        this.bakiye += tutar;
    }
    public void paraCek(double tutar){
        // Sanırım yukradaki eksi limit şeyi bana -500 kadar düşmeme izin veriyor? 
        if(tutar > bakiye + EKSI_LIMIT){
            System.out.println("Bakiye yetersiz! Lütfen Bakiyenize uygun tutar giriniz.Bakiyeniz: " +  getBakiye());
            return;
        }
        bakiye -= tutar;
    }
}
