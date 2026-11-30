-- MySQL dump 10.13  Distrib 8.0.46, for Win64 (x86_64)
--
-- Host: localhost    Database: hospital_db
-- ------------------------------------------------------
-- Server version	8.0.46

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Current Database: `hospital_db`
--

CREATE DATABASE /*!32312 IF NOT EXISTS*/ `hospital_db` /*!40100 DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci */ /*!80016 DEFAULT ENCRYPTION='N' */;

USE `hospital_db`;

--
-- Table structure for table `logs`
--

DROP TABLE IF EXISTS `logs`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `logs` (
  `log_id` bigint NOT NULL AUTO_INCREMENT,
  `user_id` int DEFAULT NULL,
  `role` varchar(20) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `action` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL,
  `timestamp` datetime NOT NULL,
  `details` varchar(500) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `prev_hash` char(64) COLLATE utf8mb4_unicode_ci NOT NULL,
  `entry_hash` char(64) COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`log_id`),
  UNIQUE KEY `entry_hash` (`entry_hash`),
  KEY `idx_logs_timestamp` (`timestamp`),
  KEY `idx_logs_user_action` (`user_id`,`action`,`timestamp`),
  CONSTRAINT `fk_log_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`) ON DELETE RESTRICT
) ENGINE=InnoDB AUTO_INCREMENT=68 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `logs`
--

LOCK TABLES `logs` WRITE;
/*!40000 ALTER TABLE `logs` DISABLE KEYS */;
INSERT INTO `logs` VALUES (1,NULL,'system','setup','2026-11-28 13:55:50','database initialised by setup_db.py','0000000000000000000000000000000000000000000000000000000000000000','f17a424eb2f3190beb40ef902fd1c179001c7296dbc467d62ade5ec4eacbde09'),(2,3,'receptionist','add','2026-11-21 05:55:51','SIMULATED demo activity','f17a424eb2f3190beb40ef902fd1c179001c7296dbc467d62ade5ec4eacbde09','02ea55ef0cd51801d205c513ea60b695321518e67bbd18403af5759882627865'),(3,2,'doctor','login','2026-11-21 10:55:51','SIMULATED demo activity','02ea55ef0cd51801d205c513ea60b695321518e67bbd18403af5759882627865','7c3f8c350d16047b03b60b96f53af7bb2e91c32406501835dc0078cae32c15a9'),(4,3,'receptionist','login','2026-11-21 10:55:51','SIMULATED demo activity','7c3f8c350d16047b03b60b96f53af7bb2e91c32406501835dc0078cae32c15a9','ec1059e5e347b01d2f8f8e8d10db192b3a4a36847457e0fd4688a43f2e3f730d'),(5,2,'doctor','export','2026-11-21 12:55:51','SIMULATED demo activity','ec1059e5e347b01d2f8f8e8d10db192b3a4a36847457e0fd4688a43f2e3f730d','0ab2b7e7a1f13828ce500e832bd3e2844acdc2ced69e61410e8a7c5b91b99721'),(6,3,'receptionist','add','2026-11-21 12:55:51','SIMULATED demo activity','0ab2b7e7a1f13828ce500e832bd3e2844acdc2ced69e61410e8a7c5b91b99721','2797787258e55be71f39b586ba18a78de6dcada5c55f2bc9d19a440510b1dc42'),(7,3,'receptionist','view','2026-11-21 12:55:51','SIMULATED demo activity','2797787258e55be71f39b586ba18a78de6dcada5c55f2bc9d19a440510b1dc42','61e39c944b3e681cf617c9ff5a3d34e5ca85e290ccc277d8d1abb7a8042a8b8b'),(8,1,'admin','anonymization','2026-11-21 13:55:51','SIMULATED demo activity','61e39c944b3e681cf617c9ff5a3d34e5ca85e290ccc277d8d1abb7a8042a8b8b','db13d3c187b2e718bee4e4cfad197dc267a3e0f284ee2cd7e7736d7593c9a427'),(9,3,'receptionist','login','2026-11-21 13:55:51','SIMULATED demo activity','db13d3c187b2e718bee4e4cfad197dc267a3e0f284ee2cd7e7736d7593c9a427','f6d5e13f9a33ade3b0dfb171a52cb93fd42790dde5c5b83f71250597b2255fdb'),(10,3,'receptionist','login','2026-11-22 05:55:51','SIMULATED demo activity','f6d5e13f9a33ade3b0dfb171a52cb93fd42790dde5c5b83f71250597b2255fdb','c0553e74752f5db0bf339c238e969e46add21d0cb7876bf40ab2e1875911750c'),(11,1,'admin','verify_logs','2026-11-22 06:55:51','SIMULATED demo activity','c0553e74752f5db0bf339c238e969e46add21d0cb7876bf40ab2e1875911750c','3661bdc8da8b6246fc9b4e17ec8ee41c3085d2b94c83542df5eaf3641e5535b7'),(12,1,'admin','view_raw','2026-11-22 07:55:51','SIMULATED demo activity','3661bdc8da8b6246fc9b4e17ec8ee41c3085d2b94c83542df5eaf3641e5535b7','1885ee15f205982374453cc8f81caeb753ac55e3d536d236e3b2485e5647ce7c'),(13,1,'admin','anonymization','2026-11-22 08:55:51','SIMULATED demo activity','1885ee15f205982374453cc8f81caeb753ac55e3d536d236e3b2485e5647ce7c','ad972c0885c19121148c15ca0d0bbe89a407af3d799e9a42e908ab43139b1602'),(14,3,'receptionist','update','2026-11-22 08:55:51','SIMULATED demo activity','ad972c0885c19121148c15ca0d0bbe89a407af3d799e9a42e908ab43139b1602','f0b040a1ef63fc0259480bf8e419fe2d05edf0c6cd9d170981872c3d58ea1fce'),(15,1,'admin','login','2026-11-22 09:55:51','SIMULATED demo activity','f0b040a1ef63fc0259480bf8e419fe2d05edf0c6cd9d170981872c3d58ea1fce','d1fd0c31354d0ba36d6610bb36b0d740dd76d9d0f9ce34101b9b8be1b15503bf'),(16,2,'doctor','view','2026-11-22 10:55:51','SIMULATED demo activity','d1fd0c31354d0ba36d6610bb36b0d740dd76d9d0f9ce34101b9b8be1b15503bf','056b91bfd6e3658c39c0b820b81eb13aaac9711d1f64aa35d8678baa1d32e586'),(17,1,'admin','export','2026-11-22 11:55:51','SIMULATED demo activity','056b91bfd6e3658c39c0b820b81eb13aaac9711d1f64aa35d8678baa1d32e586','819a7cf8e2cb3575d1a23f5d1a966eab953ee214b657699bc2f4f7be76915c3d'),(18,2,'doctor','login','2026-11-22 12:55:51','SIMULATED demo activity','819a7cf8e2cb3575d1a23f5d1a966eab953ee214b657699bc2f4f7be76915c3d','3a340f84a0198a4cdff9e5db4c67af32c20dd9a33fcea8edbfcd10f8035a97e3'),(19,3,'receptionist','update','2026-11-22 12:55:51','SIMULATED demo activity','3a340f84a0198a4cdff9e5db4c67af32c20dd9a33fcea8edbfcd10f8035a97e3','a2a0a03899d841c09b15e29362ac13e6bfb0886669b186e13b23d0fbc32be47f'),(20,3,'receptionist','view','2026-11-22 13:55:51','SIMULATED demo activity','a2a0a03899d841c09b15e29362ac13e6bfb0886669b186e13b23d0fbc32be47f','1193994ed323c963ce609560febbfff0177ff25b82465ccb4ec121fdfa971503'),(21,1,'admin','verify_logs','2026-11-23 08:55:51','SIMULATED demo activity','1193994ed323c963ce609560febbfff0177ff25b82465ccb4ec121fdfa971503','8443ffe61a84fac2d181accd3b7211dc826ad297da172554d8639d92f99fab4c'),(22,1,'admin','verify_logs','2026-11-23 09:55:51','SIMULATED demo activity','8443ffe61a84fac2d181accd3b7211dc826ad297da172554d8639d92f99fab4c','11155922e2df415b44dee7917d76c22185574bf26e18b1432f58691c8b87bd75'),(23,1,'admin','login','2026-11-23 10:55:51','SIMULATED demo activity','11155922e2df415b44dee7917d76c22185574bf26e18b1432f58691c8b87bd75','49b45cb14568fb2c53a71b9ad433d4900753ec1c869fe964b4d7c0ce158d211b'),(24,2,'doctor','view','2026-11-23 10:55:51','SIMULATED demo activity','49b45cb14568fb2c53a71b9ad433d4900753ec1c869fe964b4d7c0ce158d211b','b93751490d1618e8e0b65c89f7a2442b5d913ab9cb5aafc2efbea911a4d70067'),(25,3,'receptionist','login','2026-11-23 10:55:51','SIMULATED demo activity','b93751490d1618e8e0b65c89f7a2442b5d913ab9cb5aafc2efbea911a4d70067','4614f2204525c834f2de280c67eac0189730dfb3821e2ec46a6f7069b6715990'),(26,1,'admin','verify_logs','2026-11-23 12:55:51','SIMULATED demo activity','4614f2204525c834f2de280c67eac0189730dfb3821e2ec46a6f7069b6715990','0c67349dc20782ef6faaa27f6a39472f228dcab326be6f40c778763850734d7e'),(27,2,'doctor','export','2026-11-24 04:55:51','SIMULATED demo activity','0c67349dc20782ef6faaa27f6a39472f228dcab326be6f40c778763850734d7e','f9cfe73d9646bd0d27b066051e76b44fef9191dc8a279f7099cd27b336a225b5'),(28,3,'receptionist','add','2026-11-24 05:55:51','SIMULATED demo activity','f9cfe73d9646bd0d27b066051e76b44fef9191dc8a279f7099cd27b336a225b5','7dcea8794d0b9beb217d8572248f21f1f76f19480ce003c7ea4f8d1cceec6e48'),(29,1,'admin','anonymization','2026-11-24 08:55:51','SIMULATED demo activity','7dcea8794d0b9beb217d8572248f21f1f76f19480ce003c7ea4f8d1cceec6e48','e305f0dda6ac3299a630205575930680f9bfdfac188c3148482dff40192dd44e'),(30,1,'admin','view_raw','2026-11-24 08:55:51','SIMULATED demo activity','e305f0dda6ac3299a630205575930680f9bfdfac188c3148482dff40192dd44e','b599235678131b8ca6fc9e0772f2f6c6a324de586e6caa220684c16d40321986'),(31,1,'admin','export','2026-11-24 09:55:51','SIMULATED demo activity','b599235678131b8ca6fc9e0772f2f6c6a324de586e6caa220684c16d40321986','63f21e38494f1c266aafc02d973e8480cd1a908a15b352287c00780bda8b4f4c'),(32,1,'admin','anonymization','2026-11-24 10:55:51','SIMULATED demo activity','63f21e38494f1c266aafc02d973e8480cd1a908a15b352287c00780bda8b4f4c','9cd70f6a7ccb157a108182e7a9d9dad85372bb6ffc4c836e49f364c80a59755d'),(33,3,'receptionist','view','2026-11-24 11:55:51','SIMULATED demo activity','9cd70f6a7ccb157a108182e7a9d9dad85372bb6ffc4c836e49f364c80a59755d','c8c1256d6d2c3e824afd03eb28036ffd3e911321bb814d309bd6d4a016c0c580'),(34,3,'receptionist','view','2026-11-25 04:55:51','SIMULATED demo activity','c8c1256d6d2c3e824afd03eb28036ffd3e911321bb814d309bd6d4a016c0c580','1b3c3e4369b410c54526ef33ca6ab6bdf96afcf6458bbd655fe4ec7e7f4f9067'),(35,3,'receptionist','update','2026-11-25 05:55:51','SIMULATED demo activity','1b3c3e4369b410c54526ef33ca6ab6bdf96afcf6458bbd655fe4ec7e7f4f9067','f2f064d7645f2bff14c03b26b1f975ac70426d5916e0b0342f8116b249de45e2'),(36,2,'doctor','view','2026-11-25 06:55:51','SIMULATED demo activity','f2f064d7645f2bff14c03b26b1f975ac70426d5916e0b0342f8116b249de45e2','bb7508764b767c5100b00ba75caff4e992e3e11a5398bcb381bb5a453d122e27'),(37,2,'doctor','login','2026-11-25 08:55:51','SIMULATED demo activity','bb7508764b767c5100b00ba75caff4e992e3e11a5398bcb381bb5a453d122e27','3b21cf6d7fd6d53639ef7862f3834e47d641cd9deb2928740de9e8aa8df80a9c'),(38,1,'admin','verify_logs','2026-11-25 09:55:51','SIMULATED demo activity','3b21cf6d7fd6d53639ef7862f3834e47d641cd9deb2928740de9e8aa8df80a9c','73c9bf3cc65f0b40a3181f4b9065544031104a92f1e67853dec5e60a09963a38'),(39,2,'doctor','login','2026-11-25 09:55:51','SIMULATED demo activity','73c9bf3cc65f0b40a3181f4b9065544031104a92f1e67853dec5e60a09963a38','9d03e77f291f6d9782e304bc1c47672b7363adae80d59612e300b5c38bb74f9b'),(40,1,'admin','anonymization','2026-11-25 10:55:51','SIMULATED demo activity','9d03e77f291f6d9782e304bc1c47672b7363adae80d59612e300b5c38bb74f9b','9d017b4cb0a7c6221251698707f2c54d44a95edda32be440ea253830cdcd8ad3'),(41,2,'doctor','export','2026-11-25 10:55:51','SIMULATED demo activity','9d017b4cb0a7c6221251698707f2c54d44a95edda32be440ea253830cdcd8ad3','f6730fb3fbdc20ea49d92c1ccaa030be1f10d4216d0771d6c6cffb66063654c2'),(42,3,'receptionist','add','2026-11-25 11:55:51','SIMULATED demo activity','f6730fb3fbdc20ea49d92c1ccaa030be1f10d4216d0771d6c6cffb66063654c2','115790c7ffedb175652985a060848b7164278cba0d0d8a769e4ecec7bf6e2e6a'),(43,3,'receptionist','update','2026-11-25 11:55:51','SIMULATED demo activity','115790c7ffedb175652985a060848b7164278cba0d0d8a769e4ecec7bf6e2e6a','9c2d0e0a8339f0d90ad69930199ebe1e838fc9fad74eebb86ed265726c8256a1'),(44,1,'admin','anonymization','2026-11-25 13:55:51','SIMULATED demo activity','9c2d0e0a8339f0d90ad69930199ebe1e838fc9fad74eebb86ed265726c8256a1','fe43d9b6ed74d70af3210dcb2bef827ffcad4678515e4d883ef9e3b7f5006cde'),(45,1,'admin','view_raw','2026-11-25 13:55:51','SIMULATED demo activity','fe43d9b6ed74d70af3210dcb2bef827ffcad4678515e4d883ef9e3b7f5006cde','9c83db8aabcd84399f8c40ffb129c4baa48ad9a2194e85222a312ff5896d107f'),(46,3,'receptionist','view','2026-11-26 04:55:51','SIMULATED demo activity','9c83db8aabcd84399f8c40ffb129c4baa48ad9a2194e85222a312ff5896d107f','daf21c5f1f64abbfb711773366e5c3ff235d187b5e84a900c38779d764a95ede'),(47,1,'admin','export','2026-11-26 05:55:51','SIMULATED demo activity','daf21c5f1f64abbfb711773366e5c3ff235d187b5e84a900c38779d764a95ede','397c221978bfc3092e299b84dec0169501eea7ce96cead414735e0dac1bb9721'),(48,3,'receptionist','login','2026-11-26 05:55:51','SIMULATED demo activity','397c221978bfc3092e299b84dec0169501eea7ce96cead414735e0dac1bb9721','b29ea127a602cd479536121dfcd47667690b7cca56665aec4cd2486eaab6e2cc'),(49,3,'receptionist','update','2026-11-26 05:55:51','SIMULATED demo activity','b29ea127a602cd479536121dfcd47667690b7cca56665aec4cd2486eaab6e2cc','ef0913ecc177a47e33646b04466304aa998fa8a0fda3eb9f669da49dcbcdc9aa'),(50,1,'admin','anonymization','2026-11-26 07:55:51','SIMULATED demo activity','ef0913ecc177a47e33646b04466304aa998fa8a0fda3eb9f669da49dcbcdc9aa','cc102f3d451d89842c05d23448716b1feae24d6f8084e2bd3892edd17c19c2c0'),(51,2,'doctor','export','2026-11-26 07:55:51','SIMULATED demo activity','cc102f3d451d89842c05d23448716b1feae24d6f8084e2bd3892edd17c19c2c0','da580056af80d52915322840d2904eaa68a559dcda80a5bdf080671fcfd65046'),(52,1,'admin','view_raw','2026-11-26 10:55:51','SIMULATED demo activity','da580056af80d52915322840d2904eaa68a559dcda80a5bdf080671fcfd65046','40b88ad53f39f2f39afebf00f4925ce266b5b92b4e5760213c9c842acec60dcc'),(53,1,'admin','login','2026-11-26 12:55:51','SIMULATED demo activity','40b88ad53f39f2f39afebf00f4925ce266b5b92b4e5760213c9c842acec60dcc','26d7635ddb1799fcdef87aa40b25a75bea10fb9e2b740154ca9373fecab8bab6'),(54,1,'admin','view_raw','2026-11-26 12:55:51','SIMULATED demo activity','26d7635ddb1799fcdef87aa40b25a75bea10fb9e2b740154ca9373fecab8bab6','a2c6a809c4ad10817f37099ee794325dae8e5902d3aa33280d5cd7dfe4933ec6'),(55,2,'doctor','view','2026-11-26 12:55:51','SIMULATED demo activity','a2c6a809c4ad10817f37099ee794325dae8e5902d3aa33280d5cd7dfe4933ec6','0def4ea04c2db4a063e73741f864f5f919e4a75d2b6cfede445825d0c6b92700'),(56,3,'receptionist','update','2026-11-26 12:55:51','SIMULATED demo activity','0def4ea04c2db4a063e73741f864f5f919e4a75d2b6cfede445825d0c6b92700','0fd3d978e73a908003fd96bfc4f4addfc2e96e685a7e084a41aedae2ff99027f'),(57,3,'receptionist','add','2026-11-27 04:55:51','SIMULATED demo activity','0fd3d978e73a908003fd96bfc4f4addfc2e96e685a7e084a41aedae2ff99027f','7605e96de5a72c51e834a7370cf14c04f5dc40d46af0a96039e079f7bde5d63a'),(58,3,'receptionist','update','2026-11-27 04:55:51','SIMULATED demo activity','7605e96de5a72c51e834a7370cf14c04f5dc40d46af0a96039e079f7bde5d63a','4924d6430ff9e9216d1a4db949c6321933f6391460ba065bae42b2905ef6d7f0'),(59,2,'doctor','login','2026-11-27 05:55:51','SIMULATED demo activity','4924d6430ff9e9216d1a4db949c6321933f6391460ba065bae42b2905ef6d7f0','b24cc8e00d77da5491f2c868a26d1eb3db76ea9d971ce8d72e300d20d883045d'),(60,2,'doctor','login','2026-11-27 05:55:51','SIMULATED demo activity','b24cc8e00d77da5491f2c868a26d1eb3db76ea9d971ce8d72e300d20d883045d','5722a3a2893fc765024b5a4ae61e3797a7522028d3e8a9ce72f80a4c30d46186'),(61,1,'admin','login','2026-11-27 06:55:51','SIMULATED demo activity','5722a3a2893fc765024b5a4ae61e3797a7522028d3e8a9ce72f80a4c30d46186','137a62ea07d82fef970736000e08de3979736104b9c3871079f9aded6a36b638'),(62,3,'receptionist','login','2026-11-27 06:55:51','SIMULATED demo activity','137a62ea07d82fef970736000e08de3979736104b9c3871079f9aded6a36b638','d10f159afcfed2ddb31fbb0c6826ca61d0f1c9da8704dec8c7fbd91638b052b0'),(63,1,'admin','view_raw','2026-11-27 07:55:51','SIMULATED demo activity','d10f159afcfed2ddb31fbb0c6826ca61d0f1c9da8704dec8c7fbd91638b052b0','42dd301cbdf35971b02e80df3393f1560091ca073be0efbdd662bbe8d9166e16'),(64,2,'doctor','export','2026-11-27 09:55:51','SIMULATED demo activity','42dd301cbdf35971b02e80df3393f1560091ca073be0efbdd662bbe8d9166e16','5dd3436de471526f824b9b90960ff316c786c60ae3c58a361645f906681eb6d5'),(65,3,'receptionist','login','2026-11-27 11:55:51','SIMULATED demo activity','5dd3436de471526f824b9b90960ff316c786c60ae3c58a361645f906681eb6d5','ee02f11b2fe21929548dd9f25eec03fcbf54e022610cb4f0e9ce25cfccb7af07'),(66,3,'receptionist','update','2026-11-27 11:55:51','SIMULATED demo activity','ee02f11b2fe21929548dd9f25eec03fcbf54e022610cb4f0e9ce25cfccb7af07','658575e09db21cfd2634d7040fb310da3fd55b42650095ffc9c15180541119b2'),(67,1,'admin','anonymization','2026-11-27 12:55:51','SIMULATED demo activity','658575e09db21cfd2634d7040fb310da3fd55b42650095ffc9c15180541119b2','565573d8373058f855d41c0be3a062b03aaf471c836c6c8735562e3fed6f33f2');
/*!40000 ALTER TABLE `logs` ENABLE KEYS */;
UNLOCK TABLES;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_0900_ai_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50017 DEFINER=`root`@`localhost`*/ /*!50003 TRIGGER `trg_logs_no_update` BEFORE UPDATE ON `logs` FOR EACH ROW SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Audit log is append-only: UPDATE is not allowed' */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_0900_ai_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50017 DEFINER=`root`@`localhost`*/ /*!50003 TRIGGER `trg_logs_no_delete` BEFORE DELETE ON `logs` FOR EACH ROW SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Audit log is append-only: DELETE is not allowed' */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;

--
-- Table structure for table `patients`
--

DROP TABLE IF EXISTS `patients`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `patients` (
  `patient_id` int NOT NULL AUTO_INCREMENT,
  `name` text COLLATE utf8mb4_unicode_ci NOT NULL,
  `contact` text COLLATE utf8mb4_unicode_ci NOT NULL,
  `diagnosis` text COLLATE utf8mb4_unicode_ci NOT NULL,
  `anonymized_name` varchar(20) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `anonymized_contact` varchar(20) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `anonymized_diagnosis` varchar(60) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `consent_given` tinyint(1) NOT NULL,
  `consent_date` datetime NOT NULL,
  `date_added` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `last_modified` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `created_by` int DEFAULT NULL,
  `modified_by` int DEFAULT NULL,
  PRIMARY KEY (`patient_id`),
  KEY `fk_patient_created_by` (`created_by`),
  KEY `fk_patient_modified_by` (`modified_by`),
  CONSTRAINT `fk_patient_created_by` FOREIGN KEY (`created_by`) REFERENCES `users` (`user_id`) ON DELETE SET NULL,
  CONSTRAINT `fk_patient_modified_by` FOREIGN KEY (`modified_by`) REFERENCES `users` (`user_id`) ON DELETE SET NULL,
  CONSTRAINT `chk_anon_contact_format` CHECK (((`anonymized_contact` is null) or regexp_like(`anonymized_contact`,_utf8mb4'^XXX-XXX-[0-9X]{4}$'))),
  CONSTRAINT `chk_anon_name_format` CHECK (((`anonymized_name` is null) or regexp_like(`anonymized_name`,_utf8mb4'^ANON_[0-9]+$'))),
  CONSTRAINT `chk_consent_given` CHECK ((`consent_given` = 1)),
  CONSTRAINT `chk_contact_encrypted` CHECK ((`contact` like _utf8mb4'gAAAAA%')),
  CONSTRAINT `chk_diagnosis_encrypted` CHECK ((`diagnosis` like _utf8mb4'gAAAAA%')),
  CONSTRAINT `chk_name_encrypted` CHECK ((`name` like _utf8mb4'gAAAAA%'))
) ENGINE=InnoDB AUTO_INCREMENT=9 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `patients`
--

LOCK TABLES `patients` WRITE;
/*!40000 ALTER TABLE `patients` DISABLE KEYS */;
INSERT INTO `patients` VALUES (1,'gAAAAABrCpcWIbK0ZGaAhUoxxEaK0pOSqZlxqmM3q4MPdgV5zXrR_GoZQEzPweupkWYcMD9LTap6ndhEW8piIccXfGbomYdAoA==','gAAAAABrCpcWWHy4XzsAUAYSpoK7dtJNaPiTlH3PB0dAkECtbF6hglmrtE1Z_WVjB7HxcDjPIRiKwb1E9XKvH1oaIxVUjKV5WA==','gAAAAABrCpcWeGl2y07jITxHFXd_jWUDrxXxpH7j28S8Fi0ek6c1MFyCoRwwAQqqaLeEqUwUEicV4Y9SK60cpt4Y8P7HJlbRsw==',NULL,NULL,NULL,1,'2026-11-25 13:55:50','2026-11-25 13:55:50','2026-11-25 13:55:50',3,3),(2,'gAAAAABrCpcWjflBGYTkF_MasL4eog0NRC7QliL2uV7YnAxnvJaiDUgXRDoEjw_1pL_hU5rTzVhqOg6eriL8DBJn_qlC_zPR2Q==','gAAAAABrCpcWvchign8co2jE9OOs6eMK3q4VwECKtoq9sdqCXnL5goD3RaR10nLH6ye4VablJTrFXFRFieH_TGdEvtR3FhMrrg==','gAAAAABrCpcWqbrMJ9-LphdA0O5hOqTjBxTFm1X11U9_ml4aFN9ThyELZ_M-xPrqoNxS9QJQFl_vdnxgqd0MIyqFZf9YfJL-yg==',NULL,NULL,NULL,1,'2026-11-16 13:55:50','2026-11-16 13:55:50','2026-11-16 13:55:50',3,3),(3,'gAAAAABrCpcWzhmS8OUNk3W-fa931tQQfzD1WZk-IMDuqStSaoPTltAFV2crjTEGCYKQbB6u_an45pZ_cdGZxk23IArRgttyTw==','gAAAAABrCpcW2Is-aJkv3QXGL4d64PrJaKAajv7NI0XKeIT84ZGfMxL2Q5SHMg0nGsG8OWz9tXZ9ugi50J7yV_oO4yNuiI93ow==','gAAAAABrCpcWUQTSVBFz1-UCLqr7nZ_v404gb4BjU3dNuo36cZFCXWQT6LU6Nelh_Tn3ARrwUJrJb8e4NBHR5B88bAR-3vfHDQ==',NULL,NULL,NULL,1,'2026-10-29 13:55:50','2026-10-29 13:55:50','2026-10-29 13:55:50',3,3),(4,'gAAAAABrCpcWuE80cD26QoWwuRAbKQNX0zrjXEbAx9lPEbybNPMTgTf8SVzn6fRxMk5lG56FX487xOuFMhh9YmbFPKeTiLVUxQ==','gAAAAABrCpcWq9ckQBhibEGYKNsXEwWbNLaAKgE0Tkiiwie4E9-KtKX8UajKaX0ZVk7VA-4T4BYiryNy9gDjs4HWE_mHZO1Tjw==','gAAAAABrCpcWzVF02l2nPvd933ed6lub9kdv0Z8Zqk1hRRzsOm-3LQx88NqCioTbVzTYC6rHU8lgpC2NzZJtEqg8vv2L9TVhJOUBspoF_bbK1fXig3VpiTA=',NULL,NULL,NULL,1,'2026-10-14 13:55:50','2026-10-14 13:55:50','2026-10-14 13:55:50',3,3),(5,'gAAAAABrCpcW0Kh9mDSxT0GU4xPNM4AhnfhEWXNMrRIuQiC2vSGJn15w0FcRq-9p-AyrnifEFwsOvn0pxTE-wvAgSBsS2zSx2g==','gAAAAABrCpcWjrPl1tD95hWITMfK_fYYkMcN01__dVINML-bgxb7VYNq3IXEfFi968nCoKxv2KXMRmXwwPe22sHcrPeDjUK1bw==','gAAAAABrCpcWOkqL3LoqnaYu5n7Fdr6GVKi9StIi1rAsjHAZxF1qyfJg8Uyu-I1BBnenocWADzYf1xPGCWQ0fCy5OHxirjQNRw==',NULL,NULL,NULL,1,'2026-08-30 13:55:50','2026-08-30 13:55:50','2026-08-30 13:55:50',3,3),(6,'gAAAAABrCpcWaOHWvuQlbSOO9da34WGHAVVjvu59rpljIggIquR--z1IgDR4CZ6Wd8DEJs_KZo1-9dCIDHFJ5qyD5R6SmyrOnw==','gAAAAABrCpcW2jtkuEuKM531ankXJ-H2XIENudwoXL4Y-JA_bvCHaNqdoTCdX0sQr5SPVNzZ9HoTyLx_pT-oCegmRdP8dTh3vw==','gAAAAABrCpcWDQ4q54JuDqlQNFAppNbw-SoFFXNmQgPMRxc2bgWaMk4jm2EQhzLzVG1KbMGPGBulApkcai-3ee6oIgWMCGPw4g==',NULL,NULL,NULL,1,'2026-05-12 13:55:50','2026-05-12 13:55:50','2026-05-12 13:55:50',3,3),(7,'gAAAAABrCpcW6FgZwFPFWbLMorAQtLiu8VUJF3iopWImtvgB49zAmIOVmTP7GfKM3TQfgbJlaYIwGffgNJBZoUTp2nQaEwYjbw==','gAAAAABrCpcWinc2hCXJWp7ilSs_k3MtKkdpQlNEUohAYzQNYb9UrUIMsiFwo2zhPF6NAtATiIKMhyN5uwUJq3kV4NZHzWT38g==','gAAAAABrCpcWvEfZr1jh9q6718RtY0F16noM1vaf4z1aPwVwJS22nBV0ez7pyS01gggOytgNFYDrdeT3Y9la8WW6Vi3MSwjIQYJ1K_a6vB7iQGdJltG7RoY=',NULL,NULL,NULL,1,'2025-11-13 13:55:50','2025-11-13 13:55:50','2025-11-13 13:55:50',3,3),(8,'gAAAAABrCpcWSToNiyTRb8g1_QTMNwlO33ePYHRR9yl4C_tater_wJ_VbqG0V1MY22dFptarjo1XsijGug3KrtHmd3ecm3xhyQ==','gAAAAABrCpcWOWWsOe9JoGayFx9i-Ut1aNalpnzoliAV_hP2zS4AI0AZW9_4mWSkzBLMkFh3mZyFDDlAXkMm9Hy-jllTfZZTXQ==','gAAAAABrCpcW1ZngNfeHon3AyhazhZOwhW6_BraPrBUcvZdRxeKWAhmvH9wnWfXINoE2trASRTg9knq2RRfIlkZIK2PVAdRSbdMAy6gnJj3-MXd4S4-ag68=',NULL,NULL,NULL,1,'2025-10-04 13:55:50','2025-10-04 13:55:50','2025-10-04 13:55:50',3,3);
/*!40000 ALTER TABLE `patients` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `users`
--

DROP TABLE IF EXISTS `users`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `users` (
  `user_id` int NOT NULL AUTO_INCREMENT,
  `username` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `password_hash` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `role` enum('admin','doctor','receptionist') COLLATE utf8mb4_unicode_ci NOT NULL,
  `is_active` tinyint(1) NOT NULL DEFAULT '1',
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`user_id`),
  UNIQUE KEY `username` (`username`),
  CONSTRAINT `chk_password_is_hashed` CHECK ((`password_hash` like _utf8mb4'pbkdf2_sha256$%')),
  CONSTRAINT `chk_username_len` CHECK ((char_length(`username`) >= 3))
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `users`
--

LOCK TABLES `users` WRITE;
/*!40000 ALTER TABLE `users` DISABLE KEYS */;
INSERT INTO `users` VALUES (1,'admin','pbkdf2_sha256$200000$bd06081fec50ff347d585e01bc63929d$b0b1f9d3f4730ec66e3a4cb19d25254578e5261a6e98b9ae38df29c06aa1e9ad','admin',1,'2026-11-28 13:55:49'),(2,'Dr. Bob','pbkdf2_sha256$200000$03e039d3aeeb3b23061762f055862185$a8258a5c3bdefa0d0849975cfe4f8874caf9891e7fe84dab732ee0fdd0e93cd1','doctor',1,'2026-11-28 13:55:50'),(3,'Alice_recep','pbkdf2_sha256$200000$48ed0f7e8fabbe7649aba3fa8d3817e2$b50bf5814d061b373fe2b35d43eb6f3eea8df1b1364d05209c585af86867c7f3','receptionist',1,'2026-11-28 13:55:50');
/*!40000 ALTER TABLE `users` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Dumping routines for database 'hospital_db'
--
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-11-28 13:55:52
