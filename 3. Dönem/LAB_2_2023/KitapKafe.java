package LAB_2_2023;

public class KitapKafe {
    private Masa[] masalar;

    public KitapKafe(int adet){
        this.masalar = new Masa[adet];
    }

    /* Şimdi ben böyle yapmıştım ama 2 tane sorun var. Yavaşlıktan da öte:
    1- masalar[i] == null olursa direkt for'dan çıkıyor. Sıradaki masalara bakmıyordu
    2- k.odemeYap() if içinde olduğu için her boş sandalyede 
    public boolean yerAyir(Kisi k){
        for(int i=0; i<masalar.length && masalar[i] != null; i++){
            for(int j=0; j<Masa.MAX_CAPACİTY; j++){ // masalar[i]. değil Masa. !!!
                if(masalar[i].getSandalyeler()[j] !=  null && masalar[i].getSandalyeler()[j].isDolu() == false &&  k.odemeYap(masalar[i].getSandalyeler()[j].getUcret())){
                    masalar[i].getSandalyeler()[j].setDolu(true);
                    return true;
                }
            }
        }
        return false;
    }
    */
    public boolean yerAyir(Kisi k) {
    for (int i = 0; i < masalar.length; i++) {
        if (masalar[i] != null) {
            Sandalye[] sandalyeler = masalar[i].getSandalyeler();
            
            for (int j = 0; j < sandalyeler.length; j++) {
                // Sandalye var mı ve boş mu bak
                if (sandalyeler[j] != null && !sandalyeler[j].isDolu()) {
                    // Boş sandalye bulunduysa ödeme kısmına bak
                    if (k.odemeYap(sandalyeler[j].getUcret())) {
                        sandalyeler[j].setDolu(true);
                        System.out.println(i + ".masa " + j + ".sandalyeye atandiniz");
                        return true;
                    } else {
                        // Lab Şemasında belirtilmiş ki sandalye ücretleri sabit 15 TL, o yüzden bir tanesine yetmezse hemen çıkabiliriz
                        return false;
                    }
                }
            }
        }
    }
    
    System.out.println("Bos Masa Yok");
    return false;
}
}
// Diğer iki fonksiyon kolay geldi :)