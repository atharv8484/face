const express = require('express');
const multer = require('multer');
const path = require('path');
const fs = require('fs');
const bodyParser = require("body-parser")
const app = express();
const PORT = 3000;

// Set up EJS as the view engine
app.set('view engine', 'ejs');
app.set('views', path.join(__dirname, 'views'));

// Serve static files from the "public" directory
app.use("/public", express.static(path.join(__dirname, 'public')));

// Middleware to parse JSON data
app.use(express.urlencoded({ extended: true }));
app.use(bodyParser.json());

// Multer setup for file uploads
const storage = multer.diskStorage({
  destination: function (req, file, cb) {
    cb(null, "C:\\face recognation (copy)\\public\\uploads");
    // Set uploads directory
  },
  filename: function (req, file, cb) {
      console.log(file)
      cb(null, `${Date.now()}-${file.originalname}`); // Set file name
  }
});
const upload = multer({ storage });
// Routes
app.get('/', (req, res) => {
  res.redirect("/upload");
});

app.get('/upload', (req, res) => {
  res.render('add_student');
});

app.post('/upload', upload.single('image'), (req, res) => {
  try {
      const  data  = JSON.parse(req.body.data); // JSON data from the request body
      data["attendance"] = 1
      data["filename"] = req.file.filename
      if (!req.file) {
          return res.status(400).send('No file uploaded.');
      }
      console.log(req.file)
      const dbPath = path.join(__dirname, 'public', 'dataBase', 'db.json');
      const dbPathName = path.join(__dirname, 'public', 'dataBase', 'dbName.json');

      let db = {};
      let dbName = {};

      
      if (fs.existsSync(dbPath)) {
        db = JSON.parse(fs.readFileSync(dbPath, 'utf8')); // Read existing data
        dbName = JSON.parse(fs.readFileSync(dbPathName, 'utf8')); // Read existing data

      }
    
      // Add the new entry
      db[req.file.filename] = data;
      dbName[data.name] = data
      // Write updated data to db.json
      fs.writeFileSync(dbPath, JSON.stringify(db, null, 2), 'utf8');
      fs.writeFileSync(dbPathName, JSON.stringify(dbName, null, 2), 'utf8');

      res.json({mess:"uploaded "});
  } catch (error) {
      console.error(error);
      res.status(500).send('An error occurred while uploading the data.');
  }
});

app.get("/result/:name", (req, res) => {
  let name = req.params.name;
  let dbFilePath = path.join(__dirname, 'public', 'dataBase', 'dbName.json');
  let db = JSON.parse(fs.readFileSync(dbFilePath));
  let obj = db.name
  // console.log(list.length)
  // list.forEach(obj=>{
  //   console.log("1")
  //   if(name === obj.name){
  //     console.log(obj)
  //     res.render("result", {obj:obj});
  //   }
  // })
  console.log(obj)


  res.render("result" , {obj})
});


app.get("/db" , (req , res)=>{

  res.render("db")
}).post("/db" , (req , res)=>{
  let dbFilePath = path.join(__dirname, 'public', 'dataBase', 'db.json');
  let db = JSON.parse(fs.readFileSync(dbFilePath));
  let list = Object.values(db)

  res.json({list:list})
})

// Start the server
app.listen(PORT, () => {
  console.log(`Server is running on http://localhost:${PORT}`);
});
