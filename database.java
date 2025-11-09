import java.sql.*;

public class DatabaseExample {
    public static void main(String[] args) {
        // Database connection details
        String url = "jdbc:mysql://localhost:3306/testdb"; // your DB name
        String username = "root"; // your MySQL username
        String password = "1234"; // your MySQL password

        try {
            // Load MySQL JDBC driver
            Class.forName("com.mysql.cj.jdbc.Driver");

            // Connect to the database
            Connection con = DriverManager.getConnection(url, username, password);
            System.out.println("Connected to the database successfully!");

            // Create a table (if not exists)
            Statement stmt = con.createStatement();
            String createTable = "CREATE TABLE IF NOT EXISTS students (id INT AUTO_INCREMENT PRIMARY KEY, name VARCHAR(50), age INT)";
            stmt.executeUpdate(createTable);

            // Insert sample data
            String insertData = "INSERT INTO students (name, age) VALUES ('Suman', 22)";
            stmt.executeUpdate(insertData);
            System.out.println("Data inserted successfully!");

            // Retrieve and display data
            ResultSet rs = stmt.executeQuery("SELECT * FROM students");
            while (rs.next()) {
                System.out.println("ID: " + rs.getInt("id") +
                                   ", Name: " + rs.getString("name") +
                                   ", Age: " + rs.getInt("age"));
            }

            // Close connection
            con.close();
        } catch (Exception e) {
            e.printStackTrace();
        }
    }
}
