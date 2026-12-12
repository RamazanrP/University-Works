package Uygulama_3;

public class VadeliHesap implements Hesap{
    private String sahip;
    private double bakiye;
    private paraBirimi birim;
    private int vadeAy;
    private double faizOrani;

    public VadeliHesap(String sahip, paraBirimi birim, int vadeAy, double faizOrani){
        this.sahip = sahip;
        this.birim = birim;
        this.vadeAy = vadeAy;
        this.faizOrani = faizOrani;
    }

    public String getSahip(){ return this.sahip; }
    public double getBakiye(){ return this.bakiye; }
    public paraBirimi getParaBirimi(){ return this.birim; }
    public void paraYatir(double tutar){ this.bakiye += tutar; }
    public void paraCek(double tutar){
        if(tutar > bakiye){
            System.out.println("Bakiyeniz yetersiz! Bakiyenize uygun tutarda para çekim işlemi gerçekleyiniz. Bakiyeniz: "
                + getBakiye());
            return;
        }
        bakiye -= tutar;
    }

    public double getiriHesapla(){
        double temp = bakiye;
        int i=0;
        while(i < vadeAy){
            temp *= faizOrani;
            i++;
        }
        return temp;
    }
}
