package LAB_2_2023;

public class NormalKisi extends Kisi{
    /* Bu üçünü yazmama gerek var mı? 
    private String ad;
    private int id;
    private double bakiye;
     */
    public NormalKisi(String ad, int id, double bakiye){
        super(ad, id, bakiye);
    }

    public boolean odemeYap(double tutar){
        if(getBakiye() >= tutar){
            setBakiye(getBakiye() - tutar);
            return true;
        }else{
            return false;
        }
    }
}