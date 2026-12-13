package LAB_2_2023;

public abstract class Kisi {
    private String ad;
    private int id;
    private double bakiye;

    public Kisi(String ad, int id, double bakiye){
        this.ad = ad;
        this.id = id;
        this.bakiye = bakiye;
    }

    public String getAd() {return this.ad; }
    public int getID() { return this.id; }
    public double getBakiye() { return this.bakiye; }

    public void setBakiye(double newBakiye){
        this.bakiye = newBakiye;
    }

    public String toString(){
        return "Kisi [ad=" + getAd() + ", id= " + getID() + ", bakiye=" + getBakiye() + " ]";
    }

    public abstract boolean odemeYap(double tutar);
}
