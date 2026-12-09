-- MySQL dump 10.13  Distrib 8.0.46, for Linux (x86_64)
--
-- Host: localhost    Database: seguranca_residencial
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
-- Table structure for table `acoes_dissuasao`
--

DROP TABLE IF EXISTS `acoes_dissuasao`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `acoes_dissuasao` (
  `id` int NOT NULL AUTO_INCREMENT,
  `ocorrencia_id` int NOT NULL,
  `tipo_acao` varchar(50) NOT NULL,
  `comando` varchar(100) NOT NULL,
  `executado_em` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `ocorrencia_id` (`ocorrencia_id`),
  CONSTRAINT `acoes_dissuasao_ibfk_1` FOREIGN KEY (`ocorrencia_id`) REFERENCES `ocorrencias` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=43 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `acoes_dissuasao`
--

LOCK TABLES `acoes_dissuasao` WRITE;
/*!40000 ALTER TABLE `acoes_dissuasao` DISABLE KEYS */;
INSERT INTO `acoes_dissuasao` VALUES (1,1,'SIRENE','LIGAR','2026-12-08 19:30:33'),(2,1,'ILUMINACAO','LIGAR_REFLETORES','2026-12-08 19:30:33'),(3,1,'TTS','ALERTA_INVASAO_PERIMETRO','2026-12-08 19:30:33'),(4,2,'SIRENE','LIGAR','2026-12-08 16:53:02'),(5,2,'ILUMINACAO','LIGAR_REFLETORES','2026-12-08 16:53:02'),(6,2,'TTS','ALERTA_INVASAO_PERIMETRO','2026-12-08 16:53:02'),(7,3,'SIRENE','LIGAR','2026-12-08 17:15:37'),(8,3,'ILUMINACAO','LIGAR_REFLETORES','2026-12-08 17:15:37'),(9,3,'TTS','ALERTA_INVASAO_PERIMETRO','2026-12-08 17:15:37'),(10,4,'SIRENE','LIGAR','2026-12-08 20:14:29'),(11,4,'ILUMINACAO','LIGAR_REFLETORES','2026-12-08 20:14:29'),(12,4,'TTS','ALERTA_INVASAO_PERIMETRO','2026-12-08 20:14:29'),(13,5,'SIRENE','LIGAR','2026-12-08 20:14:49'),(14,5,'ILUMINACAO','LIGAR_REFLETORES','2026-12-08 20:14:49'),(15,5,'TTS','ALERTA_INVASAO_PERIMETRO','2026-12-08 20:14:49'),(16,6,'SIRENE','LIGAR','2026-12-08 20:22:10'),(17,6,'ILUMINACAO','LIGAR_REFLETORES','2026-12-08 20:22:10'),(18,6,'TTS','ALERTA_INVASAO_PERIMETRO','2026-12-08 20:22:10'),(19,7,'SIRENE','LIGAR','2026-12-08 20:33:01'),(20,7,'ILUMINACAO','LIGAR_REFLETORES','2026-12-08 20:33:01'),(21,7,'TTS','ALERTA_INVASAO_PERIMETRO','2026-12-08 20:33:01'),(22,8,'SIRENE','LIGAR','2026-12-08 20:34:22'),(23,8,'ILUMINACAO','LIGAR_REFLETORES','2026-12-08 20:34:22'),(24,8,'TTS','ALERTA_INVASAO_PERIMETRO','2026-12-08 20:34:22'),(25,9,'SIRENE','LIGAR','2026-12-08 20:34:38'),(26,9,'ILUMINACAO','LIGAR_REFLETORES','2026-12-08 20:34:38'),(27,9,'TTS','ALERTA_INVASAO_PERIMETRO','2026-12-08 20:34:38'),(28,10,'SIRENE','LIGAR','2026-12-08 20:34:51'),(29,10,'ILUMINACAO','LIGAR_REFLETORES','2026-12-08 20:34:51'),(30,10,'TTS','ALERTA_INVASAO_PERIMETRO','2026-12-08 20:34:51'),(31,11,'SIRENE','LIGAR','2026-12-08 20:35:05'),(32,11,'ILUMINACAO','LIGAR_REFLETORES','2026-12-08 20:35:05'),(33,11,'TTS','ALERTA_INVASAO_PERIMETRO','2026-12-08 20:35:05'),(34,12,'SIRENE','LIGAR','2026-12-08 20:39:45'),(35,12,'ILUMINACAO','LIGAR_REFLETORES','2026-12-08 20:39:45'),(36,12,'TTS','ALERTA_INVASAO_PERIMETRO','2026-12-08 20:39:45'),(37,13,'SIRENE','LIGAR','2026-12-08 20:39:59'),(38,13,'ILUMINACAO','LIGAR_REFLETORES','2026-12-08 20:39:59'),(39,13,'TTS','ALERTA_INVASAO_PERIMETRO','2026-12-08 20:39:59'),(40,14,'SIRENE','LIGAR','2026-12-08 20:40:10'),(41,14,'ILUMINACAO','LIGAR_REFLETORES','2026-12-08 20:40:10'),(42,14,'TTS','ALERTA_INVASAO_PERIMETRO','2026-12-08 20:40:10');
/*!40000 ALTER TABLE `acoes_dissuasao` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `notificacoes`
--

DROP TABLE IF EXISTS `notificacoes`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `notificacoes` (
  `id` int NOT NULL AUTO_INCREMENT,
  `ocorrencia_id` int NOT NULL,
  `canal` varchar(50) NOT NULL,
  `destinatario` varchar(100) NOT NULL,
  `status` varchar(50) NOT NULL,
  `enviado_em` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `ocorrencia_id` (`ocorrencia_id`),
  CONSTRAINT `notificacoes_ibfk_1` FOREIGN KEY (`ocorrencia_id`) REFERENCES `ocorrencias` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=20 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `notificacoes`
--

LOCK TABLES `notificacoes` WRITE;
/*!40000 ALTER TABLE `notificacoes` DISABLE KEYS */;
INSERT INTO `notificacoes` VALUES (1,1,'SIP_ASTERISK','ramal_1001_proprietario','CHAMADA_DISPARADA','2026-12-08 19:30:33'),(2,2,'SIP_ASTERISK','ramal_1001_proprietario','CHAMADA_DISPARADA','2026-12-08 16:53:02'),(3,3,'SIP_ASTERISK','ramal_1001_proprietario','CHAMADA_DISPARADA','2026-12-08 17:15:37'),(4,4,'SIP_ASTERISK','ramal_1001_proprietario','CHAMADA_DISPARADA','2026-12-08 20:14:29'),(5,4,'SMS_FALLBACK','celular_proprietario','SMS_ENVIADO','2026-12-08 20:14:32'),(6,5,'SIP_ASTERISK','ramal_1001_proprietario','CHAMADA_DISPARADA','2026-12-08 20:14:49'),(7,6,'SIP_ASTERISK','ramal_1001_proprietario','CHAMADA_DISPARADA','2026-12-08 20:22:10'),(8,6,'SMS_FALLBACK','celular_proprietario','SMS_ENVIADO','2026-12-08 20:22:25'),(9,7,'SIP_ASTERISK','ramal_1001_proprietario','CHAMADA_DISPARADA','2026-12-08 20:33:01'),(10,8,'SIP_ASTERISK','ramal_1001_proprietario','CHAMADA_DISPARADA','2026-12-08 20:34:22'),(11,9,'SIP_ASTERISK','ramal_1001_proprietario','CHAMADA_DISPARADA','2026-12-08 20:34:38'),(12,10,'SIP_ASTERISK','ramal_1001_proprietario','CHAMADA_DISPARADA','2026-12-08 20:34:51'),(13,11,'SIP_ASTERISK','ramal_1001_proprietario','CHAMADA_DISPARADA','2026-12-08 20:35:05'),(14,11,'SMS_FALLBACK','celular_proprietario','SMS_ENVIADO','2026-12-08 20:35:09'),(15,12,'SIP_ASTERISK','ramal_1001_proprietario','CHAMADA_DISPARADA','2026-12-08 20:39:45'),(16,13,'SIP_ASTERISK','ramal_1001_proprietario','CHAMADA_DISPARADA','2026-12-08 20:39:59'),(17,13,'SMS_FALLBACK','celular_proprietario','SMS_ENVIADO','2026-12-08 20:40:02'),(18,14,'SIP_ASTERISK','ramal_1001_proprietario','CHAMADA_DISPARADA','2026-12-08 20:40:10'),(19,14,'SMS_FALLBACK','celular_proprietario','SMS_ENVIADO','2026-12-08 20:40:15');
/*!40000 ALTER TABLE `notificacoes` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ocorrencias`
--

DROP TABLE IF EXISTS `ocorrencias`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ocorrencias` (
  `id` int NOT NULL AUTO_INCREMENT,
  `data_hora` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `dispositivo` varchar(100) NOT NULL,
  `localizacao` varchar(100) NOT NULL,
  `caminho_midia` varchar(255) DEFAULT NULL,
  `nivel_alerta` varchar(30) DEFAULT 'CRITICO',
  `latencia_ms` int DEFAULT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=15 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ocorrencias`
--

LOCK TABLES `ocorrencias` WRITE;
/*!40000 ALTER TABLE `ocorrencias` DISABLE KEYS */;
INSERT INTO `ocorrencias` VALUES (1,'2026-12-08 19:30:33','sensor_pir_ha','Portao Principal',NULL,'CRITICO',1),(2,'2026-12-08 16:53:02','sensor_pir_ha','Portao Principal',NULL,'CRITICO',1),(3,'2026-12-08 17:15:37','sensor_pir_02','Fundos - Muro Leste','/videos/2026-12-08_17-15-33_fundos.mp4','CRITICO',2),(4,'2026-12-08 20:14:29','sensor_pir_02','Fundos - Muro Leste','/videos/2026-12-08_20-14-26_fundos.mp4','CRITICO',0),(5,'2026-12-08 20:14:49','cam_garagem_01','Garagem','/videos/2026-12-08_20-14-44_garagem.mp4','CRITICO',1),(6,'2026-12-08 20:22:10','sensor_pir_01','Portao Principal','/videos/2026-12-08_20-22-06_portao.mp4','CRITICO',0),(7,'2026-12-08 20:33:01','sensor_pir_02','Fundos - Muro Leste','/videos/2026-12-08_20-32-58_fundos.mp4','CRITICO',5),(8,'2026-12-08 20:34:22','cam_garagem_01','Garagem','/videos/2026-12-08_20-34-19_garagem.mp4','CRITICO',1),(9,'2026-12-08 20:34:38','sensor_pir_01','Portao Principal','/videos/2026-12-08_20-34-36_portao.mp4','CRITICO',0),(10,'2026-12-08 20:34:51','sensor_pir_01','Portao Principal','/videos/2026-12-08_20-34-49_portao.mp4','CRITICO',0),(11,'2026-12-08 20:35:05','sensor_pir_01','Portao Principal','/videos/2026-12-08_20-35-02_portao.mp4','CRITICO',0),(12,'2026-12-08 20:39:45','sensor_pir_01','Portao Principal','/videos/2026-12-08_20-39-43_portao.mp4','CRITICO',8),(13,'2026-12-08 20:39:59','cam_garagem_01','Garagem','/videos/2026-12-08_20-39-56_garagem.mp4','CRITICO',0),(14,'2026-12-08 20:40:10','sensor_pir_ha','Portao Principal','/videos/portao_principal.mp4','CRITICO',0);
/*!40000 ALTER TABLE `ocorrencias` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-12-08 20:40:42
