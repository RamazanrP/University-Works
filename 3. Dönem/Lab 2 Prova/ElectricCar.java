package LAB_2_Prova;

public final class ElectricCar extends Vehicle implements Chargeable{
    public static final double KWH_PRICE = 8.5;
    private int batteryLevel;

    public ElectricCar(String plate, double hourlyRate, int batteryLevel, int serial){
        super(plate, hourlyRate);
        this.uniqueId = generateUniqueIdBody(serial);
        this.batteryLevel = batteryLevel;
    }

    public String generateUniqueIdBody(int serial){
        return "ELC-" + getPlate() + "-" + serial;
    }

    public String getTypeName(){
        return "Electric Car";
    }

    public int getBattery(){
        return this.batteryLevel;
    }

    public double charge(double kwh){
        if(kwh <= 0.0) return 0.0;
        int currBattLvl = batteryLevel;
        if(100 - currBattLvl < (int)(kwh*2)){
            batteryLevel = 100;
            return (100 - currBattLvl)/2*KWH_PRICE;
        }else{
            batteryLevel += (int)(kwh*2);
            return (batteryLevel - currBattLvl)/2*KWH_PRICE;
        }
    }
    public double calculateParkingFee(int hours){
        return (double)hours*getHourlyRate()*0.8;
    }
}