package BuilderPattern;

public class Meal {

    private String burger;
    private String fries;
    private String drink;
    private String dessert;

    public void setBurger(String burger) { this.burger = burger; }
    public void setFries(String fries) { this.fries = fries; }
    public void setDrink(String drink) { this.drink = drink; }
    public void setDessert(String dessert) { this.dessert = dessert; }

    public void showItems() {
        System.out.println("Meal includes:");
        if (burger != null) System.out.println("- " + burger);
        if (fries != null) System.out.println("- " + fries);
        if (drink != null) System.out.println("- " + drink);
        if (dessert != null) System.out.println("- " + dessert);
    }

    
}
