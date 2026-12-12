package Uygulama_3;

import java.util.ArrayList;

public class Banka {
    private ArrayList<Hesap> hesaplar;

    public Banka(){
        this.hesaplar = new ArrayList<>();
    }
    public void hesapEkle(Hesap h){
        // Valla bana bir kapasite vermedi diye if kontrolü yapmadım ama yapmak da çok zor değil malumun
        if(h == null){
            System.out.println("Gecersiz hesap girdiniz!");
            return;
        }
        hesaplar.add(h);
    }

    public Hesap hesapGetir(int indeks){
        if(indeks >= hesaplar.size()){
            System.out.println("Kapasiteye uygun bir indeks giriniz!");
            return null;
        }else if(hesaplar.get(indeks) == null){
            System.out.println("Aradiginiz indekste bir hesap yok!");
            return null;
        }else{
            return hesaplar.get(indeks);
        }
    }

public void transfer(int kaynak, int hedef, double tutar) {
    if (kaynak < 0 || kaynak >= hesaplar.size()) {
        System.out.println("Kaynak olarak kapasite icerisinde bir indeks giriniz!");
        return;
    } else if (hedef < 0 || hedef >= hesaplar.size()) {
        System.out.println("Hedef olarak kapasite icerisinde bir indeks giriniz!");
        return;
    } else if (tutar <= 0) {
        System.out.println("Gecersiz tutar!");
        return;
    }

    Hesap hKaynak = hesaplar.get(kaynak);
    Hesap hHedef = hesaplar.get(hedef);

    if (hKaynak.getParaBirimi() != hHedef.getParaBirimi()) {
        System.out.println("Aktarim islemi icin secilen hesaplarin para birimi ayni olmalidir!");
        return;
    } else if ((hKaynak instanceof VadeliHesap && tutar > hKaynak.getBakiye())
            || (hKaynak instanceof VadesizHesap && tutar > hKaynak.getBakiye() + VadesizHesap.EKSI_LIMIT)) {
        System.out.println("Aktarim islemi icin secilen hesapta yeterli bakiye yok!");
        return;
    } else {
        hKaynak.paraCek(tutar);
        hHedef.paraYatir(tutar);
        System.out.println("Para aktarma islemi basariyla gerceklestirildi");
    }
}

    public double toplamBakiye(paraBirimi birim){
        double toplam = 0.0;
        for(Hesap h : hesaplar){
            if(h.getParaBirimi() == birim) toplam += h.getBakiye();
        }
        return toplam;
    }
}
