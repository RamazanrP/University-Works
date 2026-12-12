package Uygulama_3;

public interface Hesap {
    /*public String sahip;
    public Para_Birimi birim;
    public double bakiye;
    ben ilk başta bunları yazmıştım ama sonra
    fark ettm ki bu ,nterface in constructorî yok?
    sanırım bu değişkenler sadece implement edilenlerde yazılacak dedim
    bu yüzden yazmadım? Doğru mu yaptım?*/
    /*Öğrendim:
    Interface'lerden doğrudan new Hesap() diyerek obj üretilemediği için constructor'ları yoktur.
    Nesne üretilemeyen bir yerde nesneye özel (sahip, bakiye gibi) hafıza alanı da açılamaz. */
    
    void paraYatir(double tutar);
    void paraCek(double tutar);
    double getBakiye();
    String getSahip();
    paraBirimi getParaBirimi();
}
