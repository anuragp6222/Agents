package AbstractFactory;

//SubFactory 1
public class LegacyFurnitureFactory implements FurnitureFactory{

    @Override
    public Chair createChair() {
        return new LegacyChair();
    }

    @Override
    public Sofa createSofa() {
        return new LegacySofa();
    }
    
}
