package LAB_2_Prova;

import java.util.Locale;

public class FuelCar extends Vehicle{
    private String fuelType;
    
    public FuelCar(String plate, double hourlyRate, String fuelType, int serial){
        super(plate, hourlyRate);
        this.fuelType = fuelType;
        this.uniqueId = generateUniqueIdBody(serial);
    }

    // Subclass ta Override ederken abstract denilmez. concrete method olark yazılır
    public String generateUniqueIdBody(int serial){ 
        return getTypeName().substring(0, 3).toUpperCase(Locale.ENGLISH)
               + "-" + getFuelType().substring(0,3).toUpperCase(Locale.ENGLISH)
               + "-" + getPlate() + "-" + serial;
    }
    
    public String getFuelType(){
        return this.fuelType;
    }

    public String getTypeName(){
        return "Fuel Car"; 
    }
}
