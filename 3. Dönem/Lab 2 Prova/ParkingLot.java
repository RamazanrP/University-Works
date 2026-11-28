package LAB_2_Prova;

import java.util.ArrayList;
import java.util.LinkedList;

public class ParkingLot {
    private ArrayList<Vehicle> vehicles;
    private LinkedList<String> history;
    private int capacity;
    private int serialCounter;
    private double totalRevenue;

    public ParkingLot(int capacity){
        this.capacity = capacity;
        this.vehicles = new ArrayList<>();
        this.history = new LinkedList<>();
        this.serialCounter = 1000;
        this.totalRevenue = 0.0;
    }

    public FuelCar createFuelCar(String plate, double hourlyRate, String fuelType){
        return new FuelCar(plate, hourlyRate, fuelType, serialCounter++);
    }
    public ElectricCar createElectricCar(String plate, double hourlyRate, int batteryLevel){
        return new ElectricCar(plate, hourlyRate, batteryLevel, serialCounter++);
    }

    public boolean registerVehicle(Vehicle v){
        if(vehicles.size() == capacity){
            System.out.println("WARNING: Parking lot is full! Vehicle not added: "
                + v.getUniqueId());
                return false;
        }
        for(Vehicle iter : vehicles){
            if(iter.getPlate().equals(v.getPlate())){
                System.out.println("WARNING: Duplicate plate! Vehicle not added: " +
                    v.getPlate());
                return false;
            }
        }
        vehicles.add(v);
        return true;
    }

    public Vehicle findById(String id){
        for(Vehicle v : vehicles){
            if(v.getUniqueId().equals(id)){
                return v;
            }
        }
        return null;
    }

    public boolean parkIn(String id){
        Vehicle v = findById(id);
        if(v == null){
            System.out.println("ERROR: Vehicle X-999 not found.");
            return false;
        }
        if(v.parked){
            System.out.println("WARNING: " + v.getPlate() +"is already parked.");
            return false;
        }else{
            v.setParked(true);
            System.out.println(v.getUniqueId() + " parked in.");
            history.addFirst(v.getUniqueId() + " parked in.");
            return true;
        }
    }
    
    public double chargeVehicle(String id, double kwh){
        Vehicle v = findById(id);
        if(v == null){
            System.out.println("ERROR: Vehicle X-999 not found.");
            return 0.0;
        }else if(v.isParked() == false){ 
            System.out.println("WARNING: " + v.getUniqueId() + "must be parked to charge.");
            return 0.0;
        }else if(!(v instanceof Chargeable)){ // chargeable olduğunu böyle kontrol edeceğiz!
            System.out.println("WARNING: " + v.getUniqueId() + "is not chargeable.");
            return 0.0;
        }else if(kwh <= 0.0){
            System.out.println("WARNING: Invalid kWh amount.");
            return 0.0;
        }else{
            //ElectricCar elcV = (ElectricCar) v; Bu HATALIYMIŞ bunun yerine Chargeable diyerek downcasting yapılmalı
            Chargeable elcV = (Chargeable) v;
            double cost = elcV.charge(kwh); // Bunun yerine charge(kwh) kullansaydım 4 KERE ARTIYORDU
            totalRevenue += cost;
            // Unique id için v kullandık, Chargeable de kullanamıyorduk
            System.out.println(v.getUniqueId() + "charged" + kwh + "kwh." + 
                "Battery: " + elcV.getBattery() + ", Cost: " + cost + "TL.");
            history.addFirst(v.getUniqueId() + "charged" + kwh + "kwh." + 
                "Battery: " + elcV.getBattery() + ", Cost: " + cost + "TL.");
            return cost;
        }
    }

    public double parkOut(String id, int hours){
        Vehicle v = findById(id);
        if(v == null){
            System.out.println("ERROR: Vehicle X-999 not found.");
            return 0.0;
        }else if(hours <= 0){
            System.out.println("WARNING: Invalid hours");
            return 0.0;
        }else if(v.isParked() == false){
            System.out.println("WARNING: " + v.getUniqueId() + " is not parked.");
            return 0.0;
        }else{
            double fee = v.calculateParkingFee(hours);
            totalRevenue += fee; // = yazmışım dikkat
            v.setParked(false);
            System.out.println(v.getUniqueId()+ " parked out. " + hours +  "hours, "
            + fee + "TL");
            history.addFirst(v.getUniqueId()+ " parked out. " + hours +  "hours, "
            + fee + "TL");
            return v.calculateParkingFee(hours);
        }
    }

    public int getTotalElectricCarCount(){
        int count = 0;
        for(Vehicle v : vehicles){
            if(v instanceof ElectricCar) count++;
        }
        return count;
    }

    public double getAverageParkedRate(){
        int count = 0;
        double hourSum = 0.0;      
        for(Vehicle v : vehicles){
            if(v.isParked()){
                count++;
                hourSum += v.getHourlyRate();
            }
        }
        return count == 0 ? 0.0 : hourSum/count;
    }

    public void printAllVehicles(){
        for(Vehicle v : vehicles){
            System.out.println(v.toString()); // Veya direy Sysop(v) de olurdu
        }
    }

    
    public void printHistory(){
        System.out.println("History (newest first):");
        for(String s : history){ // for-each LinkedList'te çalışır
            System.out.println(s);
        }
    }
    
    public double getTotalRevenue(){
        return this.totalRevenue;
    }
}