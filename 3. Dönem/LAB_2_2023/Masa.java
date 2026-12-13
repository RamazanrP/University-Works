package LAB_2_2023;

public class Masa {
    public static final int MAX_CAPACİTY = 3;
    private Sandalye[] sandalyeler;

    public Masa(){
        this.sandalyeler = new Sandalye[MAX_CAPACİTY];
    }
    public void sandalyeEkle(Sandalye s){
        int count = 0;
        for(int i=0; i< MAX_CAPACİTY; i++){
            if(sandalyeler[i] == null){
                sandalyeler[i] = s;
                return; // UNUTMA
            }else 
                count++;
        }
        if(count == 3){
            System.out.println("Kapasite dolu oldugu icin eklenemiyor!");
        }
    }

    public void sandalyeEkle(Sandalye s, int no){
        if(no < 0 || no > 2){
            System.out.println("Gecerli bir sira no giriniz!");
            return;
        }else if(sandalyeler[no] != null){
            System.out.println("Istenen numarada zaten bir sandalye var!");
            return;
        }else{
            sandalyeler[no] = s;
            return;
        }
    }

    public void sandalyeSil(Sandalye s){
        for(int i=0;  i < MAX_CAPACİTY; i++){
            if(sandalyeler[i] == s){
                while(i+1 < MAX_CAPACİTY){
                    sandalyeler[i] = sandalyeler[i+1];
                    i++;
                }
                sandalyeler[MAX_CAPACİTY-1] = null;
                return;
            }
            // else bloklarına daha çok dikkat etmeliyim çünkü sadece iki ihtimal var.
            // Erkenden çıkıyor fpnklardan
        }
    }

    public void dolulukGoster(){
        for(Sandalye s : sandalyeler){
            if(s != null) System.out.println(s.toString() + "\n");
            else System.out.println("null");
        }
    }
    public Sandalye[] getSandalyeler() { return sandalyeler;}
}
