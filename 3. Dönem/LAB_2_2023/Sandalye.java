package LAB_2_2023;

public class Sandalye {
    private int no;
    private boolean dolu;
    private final int ucret =  15;

    public Sandalye(int no){
        this.no = no;
        this.dolu = false;
    }
    public int getNo() { return this.no; }
    public boolean isDolu() { return this.dolu; }
    public int getUcret() { return this.ucret; }
    public void setDolu(boolean d) { this.dolu = d; }

    public String toString(){
        return "Sandalye [no=" + getNo() + ", doluluk=" + isDolu() + " ]";
    }

}