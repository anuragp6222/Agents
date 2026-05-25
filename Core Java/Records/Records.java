package Records;

    
//in record we declare variable in place of parameters not inside class
public record Records(String isbn, String title, String author, int year, double price) {

    //now all variables are automatically final and private
    //also it automatically generate getter, toString, equals(), hashCode()
    //can't have setter methods

    //learn about Overriding generated method\
   @Override
    public String author(){
        return author.toUpperCase();
    }

    /*
    @Override
    public String toString(){

    }

    @Override
    public boolean equals(Object o) {
        if (this == o) return true;

        if (!(o instanceof Person person)) return false;

        // Custom equality - only compare names, ignore age

        return firstName.equalsIgnoreCase(person.firstName) &&
               lastName.equalsIgnoreCase(person.lastName);
    }
    
    // If you override equals(), you MUST override hashCode()

    @Override
    public int hashCode() {
        return Objects.hash(firstName.toLowerCase(), lastName.toLowerCase());
    }

    // Records can implement interfaces
    
    public record Point(double x, double y) implements Comparable<Point> {

    @Override
    public int compareTo(Point other) {
        // Compare by distance from origin
        double thisDistance = Math.sqrt(x * x + y * y);
        double otherDistance = Math.sqrt(other.x * other.x + other.y * other.y);
        return Double.compare(thisDistance, otherDistance);
    }
}

    */







}

