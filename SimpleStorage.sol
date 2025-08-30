pragma solidity >=0.6.0;

contract SimpleStorage {

    // public functions are automatically view var
    uint256 public favoriteNumber;


    // the type of functions can be public, private, external, and internal (external and internal for whether the function can be externally used)
    function store(uint256 _favoriteNumber) public {
        favoriteNumber = _favoriteNumber;
    }
    // View and Pure are non-state changing functions (no transactions been made, so without gas)
    // view , only read the status of the block rather than change information on it
    function retrieve() public view returns (uint256) {
        return favoriteNumber;
    }

}



//
//pragma solidity >=0.6.0;
//
//contract SimpleStorage {
//    // This will initialized to 0
//    // the defualt visibility is internal
//    // public functions are automatically view var
//    uint256 public favoriteNumber;
//    // uint256 favoriteNumber = 5;
//    bool favoriteBool;
//
//    // bool favoriteBool = false;
//    // string favoriteString = "String";
//    // int256 favoriteInt = -5;
//    // address favoriteAddress = 0xEC847814A9Ec3Fd6994612922C51b4D487c5F869;
//    // bytes32 favoriteBytes = "cat";
//
//    // The struct keyword defines a new data type
//    struct People {
//        uint256 favoriteNumber;
//        string name;
//    }
//
//    People public person = People({favoriteNumber: 2, name: "Mengzhong"});
//
//    // datatype: array of objects (create an array called 'peopel') (fexible size)
//    People[] public people;
//    // array with fixed size
//    People[1] public people1;
//
//    // datatype: Mappings, a dictionary like data sturcture, with 1 value per key
//    mapping(string => uint256) public nameToFavoriteNumber;
//
//    // data can be stored either in 'memory' or 'storage'
//    // memory: stored only during the excution of the function
//    // storage: stored even after the excution of the function
//    // strings are actually an object, an array of bytes
//    function addPerson(string memory _name, uint256 _favoriteNumber) public {
//        people.push(People({favoriteNumber: _favoriteNumber, name: _name}));
//        nameToFavoriteNumber[_name] = _favoriteNumber;
//    }
//
//    // the type of functions can be public, private, external, and internal (external and internal for whether the function can be externally used)
//    function store(uint256 _favoriteNumber) public {
//        favoriteNumber = _favoriteNumber;
//        // favoratenumber is predefined so as to be regarded as a global var
//        // uint256 test = 4;
//        // test is a local var
//    }
//    // View and Pure are non-state changing functions (no transactions been made, so without gas)
//    // view , only read the status of the block rather than change information on it
//    function retrieve() public view returns (uint256) {
//        return favoriteNumber;
//    }
//    // // pure , only for math calculation, will NOT change information on the blockchain
//    function retrieve2(uint256 _favoriteNumber) public pure returns (uint256) {
//        return _favoriteNumber + _favoriteNumber;
//    }
//}