package LAB_2_Prova;

public abstract class Vehicle {
    protected String plate;
    protected double hourlyRate;
    protected String uniqueId;
    protected boolean parked;
    
    public Vehicle(String plate, double hourlyRate){
        this.plate = plate;
        this.hourlyRate = hourlyRate;
        this.parked = false;
        // uniqueId yi alt sınıfta atayacağız !!! 
    }

    public  abstract String generateUniqueIdBody(int serial);
    public abstract String getTypeName();
    public String getPlate(){return this.plate;}
    public double getHourlyRate(){return this.hourlyRate;}
    public void setHourlyRate(double hR){ this.hourlyRate = hR;}
    public String getUniqueId(){return this.uniqueId;}
    public boolean isParked(){return this.parked;}
    public void setParked(boolean parked){this.parked = parked;}
    public double calculateParkingFee(int hours){return hours*hourlyRate;}

    // Ben Gidip alt sınıflarda Override etmiştim ama hatalıymış
    // getTypeName() gibi methodlar alt sınıfa inerek zaten bilgiyi çekiyormuş
    public String toString(){
        String temp = this.getTypeName() + "=> Plate: " + this.getPlate() + 
        "| " + this.getHourlyRate() + "TL/hr | ID: " +  this.getUniqueId()
        + "| Status: " + ((this.isParked() == true) ? "Parked" : "Outside");
        return  temp;   
    }
}
