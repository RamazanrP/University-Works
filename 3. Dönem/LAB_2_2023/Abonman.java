package LAB_2_2023;

public class Abonman extends Kisi{
    private int kredi;
    public Abonman(String ad, int id, double bakiye, int kredi){
        super(ad, id, bakiye);
        this.kredi = kredi; 
    }
    public int getKredi() { return this.kredi; }
    public void setKredi(int k) { this.kredi = k; }
    public String toString(){
        return super.toString() + "Abonman [girisHakki=" + getKredi()/5;
    }
    public boolean odemeYap(double tutar){
        if(getKredi() >= 5){
            setKredi(getKredi() - 5);
            return true;
        }else if(getBakiye() >= tutar){
            setBakiye(getBakiye() - tutar);
            setKredi(getKredi()+1);
            return true;
        }else{
            return false;
        }
    }
}
